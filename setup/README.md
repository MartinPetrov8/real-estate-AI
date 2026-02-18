# setup/ — Environment Dependencies

Run `bash setup/install.sh` after any fresh container, migration, or rebuild.

## What's Installed

### System (apt)
| Package | Provides | Why |
|---------|----------|-----|
| poppler-utils | `pdftotext`, `pdftoppm` | PDF text extraction + PDF→image conversion |
| python3-pip | `pip3` | Install Python packages |

### Python (pip)
| Package | Import | Why |
|---------|--------|-----|
| PyMuPDF | `fitz` | Best PDF text extraction — handles image-based PDFs |
| Pillow | `PIL` | Image manipulation |

## Adding New Dependencies

1. Add to `install.sh` (in the right section)
2. Add verification check at the bottom
3. Update this README
4. Run the script to test

## When to Run
- After Docker container rebuild
- After migration to new host
- After any "command not found" errors for expected tools
- First thing on a fresh OpenClaw install
