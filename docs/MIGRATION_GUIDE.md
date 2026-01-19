# Migration Guide - Directory Reorganization

**Date**: January 18, 2026

## What Changed

The repository has been reorganized for better clarity and maintainability.

## New Structure

```
Simple-TTS/
├── demo/                  # Core TTS Pipeline (unchanged functionality)
├── web/                   # Web applications (NEW location)
│   ├── webapp.py         # Flask app (moved from root)
│   ├── streamlit_app.py  # Streamlit app (moved from root)
│   └── templates/        # HTML templates (moved from root)
├── docs/                  # All documentation (NEW location)
├── old/                   # Archived old versions (NEW)
└── [config files]         # Root level configs unchanged
```

## File Moves

### Web Applications
- `webapp.py` → `web/webapp.py`
- `streamlit_app.py` → `web/streamlit_app.py`
- `templates/` → `web/templates/`

### Documentation
- All `*.md` files → `docs/`
- `demo/explanation/` → `docs/` (then folder removed)

### Archived
- Old `app.py` (original Streamlit) → `old/app.py`
- `demo/requirements.txt` → `old/demo_requirements.txt`

### Removed
- `demo/output/` - Generated outputs (gitignored)
- `demo/test/output/` - Test outputs (gitignored)
- `demo/voices/` - Empty folder
- `demo/explanation/` - Moved to docs/
- `streamlit_outputs/` - Gitignored

## How to Update Your Setup

### If you were running the Flask webapp:

**Before:**
```bash
python webapp.py
```

**After:**
```bash
python web/webapp.py
# Or use the helper script:
./start_webapp.sh
```

### If you were running the Streamlit app:

**Before:**
```bash
streamlit run streamlit_app.py
```

**After:**
```bash
streamlit run web/streamlit_app.py
# Or use the helper script:
./start_streamlit.sh
```

### If you were using the core pipeline:

**No changes needed!**
```bash
cd demo
python pipeline.py path/to/file.docx
```

### Docker users:

**No action needed** - Dockerfile and docker-compose.yml have been updated automatically.

```bash
docker-compose up  # Still works the same
```

## Updated Scripts

The following scripts have been updated with new paths:
- ✅ `start_webapp.sh` - Updated to use `web/webapp.py`
- ✅ `start_streamlit.sh` - Updated to use `web/streamlit_app.py`
- ✅ `Dockerfile` - Updated CMD to use `web.webapp:app`

## Git Pull Instructions

If you had local changes:

```bash
# Stash your changes
git stash

# Pull the reorganization
git pull origin main

# Reapply your changes (may need manual merge)
git stash pop

# If you had modified webapp.py or streamlit_app.py:
# They are now in web/ folder
```

## Benefits of New Structure

✅ **Clearer Organization** - Web apps separated from core pipeline  
✅ **Better Documentation** - All docs in one place  
✅ **Cleaner Root** - Less clutter at top level  
✅ **Easier Navigation** - Logical grouping of related files  
✅ **Preserved History** - Old versions archived, not deleted  

## Need Help?

- Check `README.md` in root for updated usage instructions
- See `docs/PROJECT_STATUS.md` for current features
- Review `docs/README_WEBAPP.md` or `docs/README_STREAMLIT.md` for web app details

## Rollback (Not Recommended)

If you need the old structure temporarily:

```bash
git checkout <previous-commit-hash>
```

However, we recommend updating to the new structure as it's cleaner and more maintainable.
