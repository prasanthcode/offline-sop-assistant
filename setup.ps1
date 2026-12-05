python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
python ingest.py
Write-Host "Setup complete. You can now disconnect and run .\run.ps1"
