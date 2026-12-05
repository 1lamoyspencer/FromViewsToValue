# From Views to Value
A no-account Streamlit dashboard for content creators. Python 3.11 or 3.12 recommended.

## Deploy using GitHub in your browser
1. Extract this ZIP. Open your existing `fromviewstovalue` repository on GitHub.
2. Select Add file > Upload files. Drag the extracted project contents (not the ZIP or enclosing folder) into the upload area. Ensure app.py, requirements.txt, analytics.py, recommendations.py, projections.py, storage.py, styles.py and data/demo_data.csv are at the repository root or indicated subfolder. Include .streamlit/config.toml (hidden folders may need separate upload). Commit changes to the branch used by your Streamlit app.
3. Remove obsolete packages.txt if it was used by earlier versions for OCR; this app does not need it. Keep unrelated files only if desired.
4. Open share.streamlit.io, find your existing app, and confirm its repository, branch and main file app.py. It should rebuild on commit; use Manage app > Reboot if needed. If creating a new deployment, select the repository and branch and enter app.py as main file.
5. Open the app, explore Demo Data, then enter personal stats and test download/import. No secrets or API keys required.

## Local run (optional)
`pip install -r requirements.txt` then `streamlit run app.py`.
Tests: `python -m unittest discover -s tests -v`.

## Data and interpretation
Demo Data is the 102 distinct observations used in the original Instagram analysis (17 exact repeats excluded, not proven duplicate posts). Original source recorded in Assignment_2.ipynb: https://raw.githubusercontent.com/iauh23/Instagram-Reach-Analysis/main/Instagram%20data.csv . No account follower totals, dates, or content categories are supplied. Post labels are local row numbers. Impressions are not unique people. Personal data is manually entered, not fetched from social platforms. Each workspace is for one platform. Save files are JSON and replace the current workspace on import. No permanent database; session data may disappear on disconnect. Keep downloaded files private. Recommendations are hypotheses, not causal findings. Projections are constant-rate scenarios. Compare like metrics and equal-length periods; incomplete interaction totals may not be comparable.

## Verification
See TEST_RESULTS.txt. Streamlit was not installed in the build environment and installation was unavailable, so browser execution, mobile rendering and cloud deployment remain unverified. The app is not deployed by this ZIP. Participant usability testing remains to be conducted.
