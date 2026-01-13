# CORS Troubleshooting Guide

## Current Issue
CORS error: "No 'Access-Control-Allow-Origin' header is present"

## Quick Fix

### Option 1: Set CORS_ORIGINS as JSON Array (Recommended)

In your hosting platform (Render, Railway, etc.), set:

```bash
CORS_ORIGINS=["https://servoise.com","https://www.servoise.com"]
```

**Important**: Use double quotes around the entire JSON array, and double quotes around each URL.

### Option 2: Set CORS_ORIGINS as Comma-Separated String

```bash
CORS_ORIGINS=https://servoise.com,https://www.servoise.com
```

### Option 3: Use Wildcard (NOT RECOMMENDED for production)

Only use this for testing:

```bash
CORS_ORIGINS=["*"]
```

## Verify CORS is Working

### Test with curl:

```bash
# Test preflight request
curl -X OPTIONS https://api.servoise.com/api/v1/auth/google \
  -H "Origin: https://servoise.com" \
  -H "Access-Control-Request-Method: GET" \
  -v

# You should see:
# < Access-Control-Allow-Origin: https://servoise.com
# < Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS, PATCH, HEAD
# < Access-Control-Allow-Credentials: true
```

### Test actual request:

```bash
curl -X GET https://api.servoise.com/api/v1/auth/google \
  -H "Origin: https://servoise.com" \
  -v
```

## Common Issues

### 1. Environment Variable Not Set
- Check your hosting platform's environment variables
- Make sure `CORS_ORIGINS` is set correctly
- Restart the service after setting the variable

### 2. Wrong Format
- JSON array: `["https://servoise.com","https://www.servoise.com"]`
- Comma-separated: `https://servoise.com,https://www.servoise.com`
- **NOT**: `https://servoise.com https://www.servoise.com` (spaces won't work)

### 3. Missing Protocol
- ✅ Correct: `https://servoise.com`
- ❌ Wrong: `servoise.com` (missing https://)

### 4. Trailing Slash
- ✅ Correct: `https://servoise.com`
- ⚠️ Might work: `https://servoise.com/` (but avoid trailing slashes)

### 5. Case Sensitivity
- URLs are case-sensitive in CORS
- Make sure the origin matches exactly

## Debug Steps

1. **Check environment variable is set:**
   ```bash
   # In your hosting platform, verify CORS_ORIGINS is set
   ```

2. **Check backend logs:**
   - If DEBUG=True, you should see: `DEBUG: CORS origins configured: [...]`
   - Check what origins are actually being used

3. **Test from browser console:**
   ```javascript
   fetch('https://api.servoise.com/api/v1/auth/google', {
     method: 'GET',
     headers: {
       'Origin': 'https://servoise.com'
     }
   })
   .then(r => console.log('Headers:', r.headers))
   .catch(e => console.error('Error:', e))
   ```

4. **Check response headers:**
   - Open browser DevTools > Network tab
   - Look at the response headers
   - Should see `Access-Control-Allow-Origin: https://servoise.com`

## Production Checklist

- [ ] `CORS_ORIGINS` environment variable is set
- [ ] Format is correct (JSON array or comma-separated)
- [ ] Includes `https://servoise.com` (and `https://www.servoise.com` if using www)
- [ ] No trailing slashes
- [ ] Using `https://` not `http://`
- [ ] Service restarted after setting environment variable
- [ ] Tested with curl or browser

## Render-Specific Notes

In Render, when setting environment variables:
1. Go to your service > Environment
2. Add `CORS_ORIGINS` as a new variable
3. Value: `["https://servoise.com","https://www.servoise.com"]`
4. **Important**: Render might need the value without outer quotes in some cases
5. Save and redeploy

If JSON doesn't work, try comma-separated:
- Value: `https://servoise.com,https://www.servoise.com`
