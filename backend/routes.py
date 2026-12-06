from fastapi import APIRouter
from fastapi.responses import FileResponse

from backend.models import TypingSample
from backend.storage import (
    save_sample,
    load_samples,
    load_user_profiles,
    CSV_FILE,
    initialize_csv
)
from backend.biometrics import (
    build_profile,
    score_sample,
    evaluate_profiles,
    DEFAULT_THRESHOLD
)

router = APIRouter()

@router.post("/submit")
def submit_sample(sample: TypingSample):

    username = sample.username
    if sample.mode == "enroll":
        save_sample(sample)
        profiles = load_user_profiles()
        total = len(profiles.get(username, []))
        return {
            "ok": True,
            "message": (
                f"Enrollment successful for {username}. "
                f"Total enrollment samples: {total}"
            )
        }
    elif sample.mode == "verify":
        profiles = load_user_profiles()
        if username not in profiles:
            return {
                "ok": False,
                "message": (
                    f"No enrolled biometric profile found for "
                    f"{username}. Please enroll first."
                )
            }
        user_samples = profiles[username]
        profile = build_profile(user_samples)
        attempt = sample.model_dump()
        similarity = score_sample(
            profile,
            attempt
        )
        all_samples = load_samples()

        verification_samples = [
            s for s in all_samples
            if s["mode"] == "verify"
        ]

        evaluation = evaluate_profiles(
           profiles,
           verification_samples
        )
        if evaluation["ok"]:
            threshold = evaluation["metrics"]["eer_threshold"]
            threshold_source = "EER-derived threshold"
        else:
            threshold = DEFAULT_THRESHOLD
            threshold_source = "default threshold"

        authenticated = similarity >= threshold
        save_sample(sample)
        return {
            "ok": True,
            "authenticated": authenticated,
            "score": round(similarity, 5),
            "threshold": round(threshold, 5),
            "threshold_source": threshold_source,
            "message": (
                f"Authentication {'SUCCESSFUL' if authenticated else 'FAILED'} "
                f"for {username}.\n"
                f"Similarity Score: {similarity:.4f}\n"
                f"Required Threshold: {threshold:.4f}\n"
                f"Threshold Source: {threshold_source}"
            )
        }

@router.get("/evaluate")
def evaluate():

    profiles = load_user_profiles()
    all_samples = load_samples()
    verification_samples = [
        sample for sample in all_samples
        if sample["mode"] == "verify"
    ]
    return evaluate_profiles(
        profiles,
        verification_samples
    )

@router.get("/samples")
def get_samples():
    samples = load_samples()
    return {
        "ok": True,
        "total_samples": len(samples),
        "samples": samples
    }

@router.get("/profiles")
def get_profiles():
    profiles = load_user_profiles()
    return {
        "ok": True,
        "total_users": len(profiles),
        "profiles": profiles
    }

@router.get("/export")
def export_csv():
    initialize_csv()
    return FileResponse(
        path=CSV_FILE,
        media_type="text/csv",
        filename="typing_samples.csv"
    )