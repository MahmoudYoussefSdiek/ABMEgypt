# Quick Start Guide - Task 2

## Get a Token from Task 1

Run Task 1 script and grab a token from the output:

```powershell
cd Automation_Stealth_Assessment
python turnstile_automation_test.py
```

**Copy a token from the output** (shown after "Full Token:"), for example:

```
0.i16gK-VUdlUHcoDV6b_3H0caso0cyn7azf72I7OYClBzv1QW4BY4OlL6Ne4S2jtpufJRNSFQ64aJAstnZ-DNEETGJFZZof2VraNxb2geC_X1ekIRE1LjmqCm0Ls44Glf1C78MY96om7pNf9DTc3jeCg0KZjG1nnssgzkHJuFNhw0-9DcjxSF62vzYc8h2av4mQeLyf6G8LIYyyUkOg_ocRjpZVWwethmAxYEfNvEZ5yr0c2e4yYjKio8hucoDQBqBIB5BVFDZT0MPEv_h6scgx2qmzksMnJzz-_vxL_PGOMdU5IK3vTf68N2zJ9uhFMmjy_ZJkm7aixvXzQIhFfBTU5z4hxZkZB4aCOTu85QonmIX1xSCTjqDUNfsQ2e69JRoTtRpE9r2KxKCh4M2ETPWe6ddmAYuGnWRcQUfml_KVKZOaaNfJzBUNXuiSKZFBOcWlt6s29TowWU5VmEbHOz9JC1hwlUkD8mOmhwya4zxC80_1FCP9ibvWe-i3KjmjgjtT0dm82UhcSULB6ZrEvChCcZE7B3za7RVDKzBurGDY4UEgGauERkyMm8dzwQh3hKqqaQtqqpHngLds1Wyh0C9iEaq2KewTa4MANgd3RLCrebAKSY3gKRDvY_yN-GsvEY7OmQpXms3gIgZpolv8JrHK6HzjZJJj2_kkE3yxt4FFiYOZBPYncRZStHXjo05utTQfjmUxBfMuCYCUXM_PBYXpaQevQikiqSFWzcFq5RRVRgcb60zH2-2iF7hE3BaVroswX1hTJwQUtsCHGhSDCCB6wo2U5UA0FRBqcdSXGvyL2tI3ZVO5mukrsH4C1xuJCI9SP2w4f475KvCJYM2m4Ndeoa0qvpdT8xz3RW3tBBGzQ._hGzVSjsgISkdLSFgxUJHQ.7190078acf6dadd3e219f6d98c52a45e4a749a78352c076dde4e8c3d0c9334d0
```

## Run Task 2 with the Token

```powershell
cd Network_Interception_Task
python turnstile_interception.py
```

Or specify a custom token:

```powershell
python turnstile_interception.py --token "paste-your-token-here"
```

## What You'll See

1. Browser opens
2. **NO TURNSTILE WIDGET APPEARS** ← This is the key proof!
3. Page shows only the form (no CAPTCHA challenge)
4. Token gets injected automatically
5. Submit button clicked
6. **"Success! Verified"** appears ✅

## Important Notes

⚠️ **Each token can only be used ONCE**

- The default token in the script is already embedded
- For testing multiple times, get fresh tokens from Task 1
- Don't click submit in Task 1 if you want to save that token for Task 2!

⚠️ **Tokens expire quickly** (5-10 minutes)

- Get a fresh token from Task 1
- Use it immediately in Task 2
- If you get verification failure, the token may have expired

## Recording Video

To record proof:

1. Start screen recording software (OBS, Windows Game Bar, etc.)
2. Run the script
3. Show clearly that:
   - Page loads successfully
   - **Turnstile widget/iframe does NOT appear**
   - Console shows "Blocked Turnstile requests"
   - Form submits successfully
   - "Success! Verified" message appears

## Troubleshooting

**"Token injection failed"**

- Check that the token is valid (not expired, not used)
- Make sure token is complete (no truncation)

**Still see Turnstile widget**

- Interception may have failed
- Check console for blocked request messages
- Try running again

**"Verification failed" after submit**

- Token is expired (> 5-10 minutes old)
- Token already used
- Get a fresh token from Task 1

## File Structure

```
Network_Interception_Task/
├── turnstile_interception.py    # Main script
├── README.md                     # Full documentation
└── QUICK_START.md               # This file
```

## Next: Video Recording

Record a video showing:

1. ✅ Script execution
2. 🎯 **No Turnstile widget visible on page** (KEY PROOF!)
3. ✅ "Success! Verified" result

This proves complete bypass of visual CAPTCHA!
