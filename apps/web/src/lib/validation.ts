const MAX_FILE_SIZE = 20 * 1024 * 1024; // 20 MB
const ALLOWED_TYPES = ["application/pdf", "image/jpeg", "image/png"];
const ALLOWED_EXTENSIONS = [".pdf", ".jpg", ".jpeg", ".png"];
const MAX_FILENAME_LENGTH = 255;

export interface ValidationResult {
  valid: boolean;
  error?: string;
}

export function validateUpload(file: File): ValidationResult {
  const ext = file.name.toLowerCase().split(".").pop();
  if (!ext || !ALLOWED_EXTENSIONS.includes(`.${ext}`)) {
    return { valid: false, error: "Only PDF, JPG, and PNG files are accepted." };
  }

  if (file.type && !ALLOWED_TYPES.includes(file.type)) {
    return { valid: false, error: "Only PDF, JPG, and PNG files are accepted." };
  }

  if (file.size > MAX_FILE_SIZE) {
    return { valid: false, error: `File too large. Maximum size is ${MAX_FILE_SIZE / 1024 / 1024}MB.` };
  }

  if (file.size === 0) {
    return { valid: false, error: "File is empty." };
  }

  if (file.name.length > MAX_FILENAME_LENGTH) {
    return { valid: false, error: "Filename is too long." };
  }

  return { valid: true };
}
