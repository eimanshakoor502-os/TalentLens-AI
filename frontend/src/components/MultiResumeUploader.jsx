import { useRef, useState } from "react";
import { UploadCloud, FileText, X } from "lucide-react";

export default function MultiResumeUploader({
  files,
  onAdd,
  onRemove,
  max = 20,
}) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    onAdd(Array.from(e.dataTransfer.files));
  };

  return (
    <div>
      <div
        className={`dropzone ${dragging ? "dragging" : ""}`}
        onClick={() => inputRef.current.click()}
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
      >
        <UploadCloud size={32} />
        <p className="dropzone-title">Drag and drop resumes here</p>
        <p className="dropzone-sub">
          or click to browse (PDF only, up to {max} files, 5 MB each)
        </p>
        <input
          ref={inputRef}
          type="file"
          accept=".pdf"
          multiple
          hidden
          onChange={(e) => {
            const picked = Array.from(e.target.files);
            e.target.value = "";
            onAdd(picked);
          }}
        />
      </div>

      {files.length > 0 && (
        <div className="file-list">
          {files.map((file, index) => (
            <div className="file-chip" key={`${file.name}-${index}`}>
              <div className="file-chip-icon">
                <FileText size={20} />
              </div>
              <div className="file-chip-info">
                <strong>{file.name}</strong>
                <span>{(file.size / 1024).toFixed(0)} KB</span>
              </div>
              <button
                className="icon-btn"
                onClick={() => onRemove(index)}
                title="Remove file"
              >
                <X size={18} />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}