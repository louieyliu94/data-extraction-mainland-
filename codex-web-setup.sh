# Paste these lines into the "Setup script" box of the Codex cloud environment.
# They install optional Python extras for charts, PDF tables and old .xls files.
# The skill still runs without them.
python3 -m pip install --quiet matplotlib pdfplumber xlrd || echo "optional packages not installed"
python3 --version
