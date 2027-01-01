# Finish uploading the large assets with Git LFS

The GitHub connection can commit normal Git files and LFS pointer records, but it cannot transfer the binary Git LFS objects. The actual CSV/model files are included in the companion ZIP package.

1. Install Git and Git LFS on your computer.
2. Clone `https://github.com/asadjutt777/AI--lab-3B.git`.
3. Copy the complete `Anime-Recommendation-System` folder from the ZIP package into the repository root, replacing the pointer files with the actual files.
4. From the repository root, run:

```bash
git lfs install
git add .gitattributes Anime-Recommendation-System
git commit -m "Upload anime recommendation project assets with Git LFS"
git push origin main
```

Git LFS will upload the actual dataset and model contents. The remaining project files are in the ZIP package and will be added by the same command.
