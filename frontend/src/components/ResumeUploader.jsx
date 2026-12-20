import { useRef, useState } from "react";
import { UploadCloud, FileText, X } from "lucide-react";

export default function ResumeUploader({ file, onSelect, onRemove }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    const dropped = e.dataTransfer.files[0];
    if (dropped) onSelect(dropped);
  };

  if (file) {
    return (
      <div className="file-chip">
        <div className="file-chip-icon">
          <FileText size={20} />
        </div>
        <div className="file-chip-info">
          <strong>{file.name}</strong>
          <span>{(file.size / 1024).toFixed(0)} KB</span>
        </div>
        <button className="icon-btn" onClick={onRemove} title="Remove file">
          <X size={18} />
        </button>
      </div>
    );
  }

  return (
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
      <UploadCloud size={36} />
      <p className="dropzone-title">Drag and drop your resume here</p>
      <p className="dropzone-sub">or click to browse (PDF only, max 5 MB)</p>
      <input
        ref={inputRef}
        type="file"
        accept=".pdf"
        hidden
        onChange={(e) => {
          if (e.target.files[0]) onSelect(e.target.files[0]);
        }}
      />
    </div>
  );
}