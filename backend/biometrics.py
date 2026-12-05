import math
from statistics import fmean, pstdev

# Minimum scales prevent division by zero.
FEATURE_FLOORS = [
    15.0,   # Mean dwell time (ms)
    10.0,   # Dwell-time standard deviation (ms)
    20.0,   # Mean flight time (ms)
    10.0,   # Flight-time standard deviation (ms)
    0.02    # Error rate
]

DEFAULT_THRESHOLD = 0.50


def extract_features(sample):
    """
    Convert a typing sample into five statistical features.
    """

    dwell = sample["dwell_times"]
    flight = sample["flight_times"]

    if not dwell or not flight:
        raise ValueError(
            "A sample must contain dwell times and flight times."
        )

    return [
        fmean(dwell),
        pstdev(dwell) if len(dwell) > 1 else 0.0,
        fmean(flight),
        pstdev(flight) if len(flight) > 1 else 0.0,
        float(sample["error_rate"])
    ]


def build_profile(samples):
    """
    Each profile contains:
    - Mean feature values
    - Standard deviations
    - Number of enrollment samples
    """

    if not samples:
        raise ValueError("Cannot build a profile without samples.")

    vectors = [extract_features(sample) for sample in samples]

    feature_count = len(FEATURE_FLOORS)

    centers = []
    scales = []

    for index in range(feature_count):

        values = [vector[index] for vector in vectors]
        centers.append(fmean(values))

        if len(values) > 1:
            deviation = pstdev(values)
        else:
            deviation = 0.0

        scales.append(
            max(deviation, FEATURE_FLOORS[index])
        )

    return {
        "center": centers,
        "scale": scales,
        "sample_count": len(samples)
    }


def score_sample(profile, sample):
    features = extract_features(sample)

    center = profile["center"]
    scales = profile["scale"]

    squared_distance = 0.0
    for index in range(len(features)):
        z_score = (
            (features[index] - center[index])
            / scales[index]
        )
        squared_distance += z_score ** 2
    mean_squared_distance = (
        squared_distance / len(features)
    )
    similarity = math.exp(
        -0.5 * mean_squared_distance
    )
    return max(0.0, min(1.0, similarity))


def calculate_roc(genuine_scores, impostor_scores):
    """
    Genuine:
        The sample belongs to the claimed user.

    Impostor:
        The sample belongs to a different user.
    """
    if not genuine_scores or not impostor_scores:
        return None
    all_scores = genuine_scores + impostor_scores
    unique_scores = sorted(
        set(all_scores),
        reverse=True
    )
    thresholds = (
        [max(all_scores) + 1e-9]
        + unique_scores
        + [min(all_scores) - 1e-9]
    )
    roc_points = []
    for threshold in thresholds:
        genuine_accepted = sum(
            score >= threshold
            for score in genuine_scores
        )
        impostor_accepted = sum(
            score >= threshold
            for score in impostor_scores
        )

        tpr = genuine_accepted / len(genuine_scores)
        fmr = impostor_accepted / len(impostor_scores)
        fnmr = 1.0 - tpr

        roc_points.append({
            "threshold": threshold,
            "fmr": fmr,
            "tpr": tpr,
            "fnmr": fnmr
        })
    roc_points.sort(
        key=lambda point: (point["fmr"], point["tpr"])
    )

    auc = 0.0

    for index in range(1, len(roc_points)):
        x1 = roc_points[index - 1]["fmr"]
        x2 = roc_points[index]["fmr"]

        y1 = roc_points[index - 1]["tpr"]
        y2 = roc_points[index]["tpr"]

        auc += (
            (x2 - x1) * (y1 + y2) / 2.0
        )
    eer_point = min(
        roc_points,
        key=lambda point: (
            abs(point["fmr"] - point["fnmr"]),
            point["fmr"]
        )
    )
    eer = (
        eer_point["fmr"] + eer_point["fnmr"]
    ) / 2.0
    return {
        "auc": auc,
        "eer": eer,
        "eer_threshold": eer_point["threshold"],
        "fmr_at_eer": eer_point["fmr"],
        "fnmr_at_eer": eer_point["fnmr"],
        "roc": roc_points
    }


def evaluate_profiles(profiles, verification_samples):
    if len(profiles) < 2:
        return {
            "ok": False,
            "message": "At least two enrolled users are required.",
            "roc": []
        }
    if not verification_samples:
        return {
            "ok": False,
            "message": "No verification attempts recorded yet.",
            "roc": []
        }
    profile_models = {
        username: build_profile(samples)
        for username, samples in profiles.items()
    }

    genuine_scores = []
    impostor_scores = []

    for sample in verification_samples:
        username = sample["username"]
        if username not in profile_models:
            continue
        # Genuine comparison: sample against its own profile.
        genuine_score = score_sample(
            profile_models[username],
            sample
        )
        genuine_scores.append(genuine_score)

        # Impostor comparisons: same sample against other users.
        for other_username, other_profile in profile_models.items():
            if other_username == username:
                continue
            impostor_score = score_sample(
                other_profile,
                sample
            )
            impostor_scores.append(impostor_score)

    result = calculate_roc(
        genuine_scores,
        impostor_scores
    )
    if result is None:
        return {
            "ok": False,
            "message": "Insufficient data for ROC/AUC evaluation.",
            "roc": []
        }
    return {
        "ok": True,
        "message": "Biometric evaluation completed successfully.",

        "metrics": {
            "users": len(profiles),

            "total_samples": sum(
                len(samples) for samples in profiles.values()
            ),

            "verification_attempts": len(verification_samples),

            "genuine_trials": len(genuine_scores),
            "impostor_trials": len(impostor_scores),

            "auc": round(result["auc"], 5),
            "eer": round(result["eer"], 5),

            "eer_threshold": round(result["eer_threshold"], 5),
            "fmr_at_eer": round(result["fmr_at_eer"], 5),
            "fnmr_at_eer": round(result["fnmr_at_eer"], 5)
        },
        "roc": result["roc"]
    }
