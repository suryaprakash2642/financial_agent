# Setup OpenAI API Key

## Steps to Configure:

1. **Get your API key from OpenAI:**
   - Visit: https://platform.openai.com/account/api-keys
   - Create new secret key
   - Copy the key

2. **Set the API key (Choose one method):**

   **Method A: Windows Environment Variable**
   ```powershell
   # In PowerShell as Administrator:
   [Environment]::SetEnvironmentVariable("OPENAI_API_KEY", "sk-proj-YOUR_KEY_HERE", "User")
   ```
   Then restart PowerShell.

   **Method B: .env File**
   ```bash
   # Create file: .env in the project root
   # Add this line:
   OPENAI_API_KEY=sk-proj-YOUR_KEY_HERE
   ```

   **Method C: Set in current session**
   ```powershell
   $env:OPENAI_API_KEY = "sk-proj-YOUR_KEY_HERE"
   python main.py
   ```

3. **Verify it works:**
   ```bash
   python -c "import os; print('API Key set' if os.getenv('OPENAI_API_KEY') else 'API Key NOT set')"
   ```

## Then run:
```bash
python main.py
```
