# Automated Workflow - Task 2

## How It Works Now (Fully Automated!)

### Step 1: Get Fresh Token

```powershell
cd Automation_Stealth_Assessment
python get_fresh_token.py
```

**What happens:**

- ✅ Opens browser
- ✅ Waits for Turnstile verification
- ✅ Captures token
- 💾 **Automatically saves to `fresh_token.txt`**
- ⚠️ Does NOT submit (keeps token valid)

### Step 2: Run Task 2 Immediately

```powershell
cd ..\Network_Interception_Task
python turnstile_interception.py
```

**What happens:**

- 🔍 **Automatically reads token from `fresh_token.txt`**
- 🚫 Blocks Turnstile from loading
- 💉 Injects the fresh token
- ✅ Submits and gets "Success!"

---

## That's It! 🎉

No more manual copying/pasting! The system automatically:

1. Saves fresh tokens to file
2. Reads tokens from file
3. Each new run of `get_fresh_token.py` **overwrites** the old token

---

## Full Example

```powershell
# Terminal 1: Get fresh token
cd Automation_Stealth_Assessment
python get_fresh_token.py

# Wait for token to be captured (browser opens, gets token, saves file)

# Terminal 2: Use the token immediately
cd ..\Network_Interception_Task
python turnstile_interception.py

# SUCCESS! Task 2 complete
```

---

## Token File Location

```
Automation_Stealth_Assessment/
├── get_fresh_token.py
├── fresh_token.txt          ← Token saved here
└── ...

Network_Interception_Task/
├── turnstile_interception.py  ← Reads token from above
└── ...
```

---

## Advanced Usage

### Override with custom token

```powershell
python turnstile_interception.py --token "your-custom-token"
```

### Check what token is stored

```powershell
cat ..\Automation_Stealth_Assessment\fresh_token.txt
```

---

## Troubleshooting

**"No fresh_token.txt found"**
→ Run `get_fresh_token.py` first

**"timeout-or-duplicate" error**
→ Token expired or already used
→ Run `get_fresh_token.py` again to get new token

**Token file exists but still fails**
→ Token may be expired (>5-10 minutes old)
→ Get fresh token again

---

## Benefits

✅ **No manual copy/paste**
✅ **Automatic token management**
✅ **Simple workflow**
✅ **File-based communication**
✅ **Easy to integrate into automation scripts**

---

## For Video Recording

1. Run `get_fresh_token.py`
2. **Immediately** run `turnstile_interception.py`
3. Record showing:
   - Token was read automatically
   - Turnstile never appears
   - Form submits successfully
   - "Success! Verified" message
