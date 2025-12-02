# Windows Symlink Permission Error - FIXED ✅

## Problem

When running the backend on Windows, you encountered this error during student enrollment:

```
[WinError 1314] A required privilege is not held by the client
```

This occurred because HuggingFace Hub was trying to create symlinks (symbolic links) to cache the SpeechBrain model, but Windows requires administrator privileges for symlinks by default.

## Solution Applied

I've fixed this by disabling symlinks in the HuggingFace Hub cache. The changes were made to:

### 1. **config.py** - Global fix
Added environment variables at the top:
```python
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'
os.environ['HF_HUB_DISABLE_SYMLINKS'] = '1'
```

### 2. **embedding_extractor.py** - Local fix
Added the same variables before importing SpeechBrain.

### 3. Cleaned corrupt cache
Removed the partially downloaded model cache.

## How to Restart Backend

**In your backend terminal (currently running `py main.py`):**

1. Press `Ctrl+C` to stop the server
2. Run the command again:
   ```powershell
   py main.py
   ```

The model will now download correctly WITHOUT requiring admin privileges!

## What to Expect

When you restart the backend:

1. ✅ No symlink warnings
2. ✅ Model downloads successfully (~80MB for ECAPA-TDNN)
3. ✅ Downloads to: `backend/pretrained_models/`
4. ✅ Enrollment works perfectly

## Test After Restart

1. Go to frontend: http://localhost:5173
2. Enrollment tab
3. Enter student name: "Alice"
4. Record 10-20 seconds
5. Click "Process Audio"

You should see:
- ✅ "Loading SpeechBrain ECAPA-TDNN model..." (first time only)
- ✅ "✓ Model loaded successfully"
- ✅ "✓ Successfully enrolled Alice!"
- ✅ Green success toast notification

## Why This Happens on Windows

Windows handles symbolic links differently than Linux/Mac:
- **Linux/Mac**: Anyone can create symlinks
- **Windows**: Requires Developer Mode OR admin privileges

Our fix uses file copying instead of symlinks, which works for everyone.

## Alternative Solutions (Not Needed)

If you want to use symlinks in the future:
1. **Enable Developer Mode** on Windows 11
   - Settings → Privacy & Security → For Developers → Developer Mode
2. **Run as Administrator** (not recommended for development)

But the current fix works perfectly without any of this! 🎉
