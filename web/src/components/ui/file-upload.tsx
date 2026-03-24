import { UploadCloud } from "lucide-react";
import { useRef } from "react";

type FileUploadProps = {
  files: File[];
  onFilesChange: (files: File[]) => void;
};

export default function FileUpload({ files, onFilesChange }: FileUploadProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);

  return (
    <div className="rounded-2xl border border-dashed border-cyan-400/40 bg-white/[0.03] p-5 backdrop-blur-xl">
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        className="flex w-full items-center justify-center gap-2 rounded-xl border border-white/15 bg-black/25 px-4 py-6 text-sm text-white/80 transition hover:border-cyan-300/50"
      >
        <UploadCloud className="h-5 w-5 text-cyan-300" />
        Drag and drop or click to upload PDF, DOCX, TXT files
      </button>

      <input
        ref={inputRef}
        type="file"
        multiple
        accept=".pdf,.docx,.txt"
        className="hidden"
        onChange={(event) => onFilesChange(Array.from(event.target.files ?? []))}
      />

      {files.length > 0 && (
        <ul className="mt-3 space-y-1 text-sm text-white/75">
          {files.map((file) => (
            <li key={file.name} className="rounded-lg border border-white/10 bg-black/20 px-3 py-1.5">
              {file.name}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
