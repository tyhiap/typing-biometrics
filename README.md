# Keystroke Biometrics

## Installation:

Install the required dependencies.

From the main project folder:


python -m pip install -r backend/requirements.txt


Or, from inside the backend folder:


python -m pip install -r requirements.txt


## Running the Application:

**Important:** Run this command from the main project folder, not inside `backend`.


python -m uvicorn backend.main:app --reload


Once running, open:

http://127.0.0.1:8000

## How to use:

1. Enter a username.
2. Select **Enroll** to create a typing profile.
3. Submit multiple typing samples.
4. Select **Authenticate** to test verification.
5. Select **Generate FMR / FNMR & ROC-AUC Graph** to view evaluation results.

Press `CTRL + C` to stop the server.

## Design choices:

Why pop std dev?
It helps establish normal user typing patterns, by measuring changes across all samples.

Why feature floors?
It prevents division by zero and small std dev from affecting a profile disproportionately.

Why exponential similarity scores?
Converts distance into a score between 0 and 1. Higher = More Similar.

Why leave-one-out?
Prevents artificial favorability in comparisions by making sure a sample isn't compared to a profile with itself.

What does EER tell you (compared to AUC)?
EER identifies the point where False Match Rate (FMR) and False Non-Match Rate (FNMR) are roughly equal.