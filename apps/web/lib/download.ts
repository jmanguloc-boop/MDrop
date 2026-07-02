export function stripExtension(filename: string): string {
  const lastDot = filename.lastIndexOf(".");
  return lastDot > 0 ? filename.slice(0, lastDot) : filename;
}

export function downloadTextFile(
  content: string,
  originalFilename: string,
  extension: string,
  mime: string
): void {
  const filename = `${stripExtension(originalFilename)}.${extension}`;
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);

  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);

  URL.revokeObjectURL(url);
}

export function downloadMarkdown(markdown: string, originalFilename: string): void {
  downloadTextFile(markdown, originalFilename, "md", "text/markdown");
}
