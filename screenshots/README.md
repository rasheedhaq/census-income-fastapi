# Evidence screenshots (to be captured by the learner)

These must come from the real Azure DevOps project and the real Azure App
Service deployment. None of them are faked or generated locally.

| File | What it must show |
| --- | --- |
| `continuous_integration.png` | Azure Pipelines run on `main`: CI stage green with pytest (13 passed) and flake8 steps |
| `continuous_deployment.png` | Same run: CD stage "Deploy to Azure App Service" succeeded (automatic, after CI) |
| `live_get.png` | Browser on the live root URL `https://<app>.azurewebsites.net/` showing the welcome message |
| `live_post.png` | Terminal running `python live_post.py --url https://<app>.azurewebsites.net` showing status code 200 and the prediction |

Do not include any PAT, publish profile, key or token in a screenshot.
