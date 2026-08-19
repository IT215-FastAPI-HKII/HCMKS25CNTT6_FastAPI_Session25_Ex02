import uuid
from pathlib import Path
from fastapi import FastAPI, File, Form, UploadFile, HTTPException, status

app = FastAPI()

UPLOAD_FOLDER = Path("storage/documents")
MAX_FILE_SIZE = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".ppt", ".pptx"}
ALLOWED_DOC_TYPES = {"lecture", "assignment", "reference"}
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):
    title = title.strip()
    if not title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Tên tài liệu không được để trống"
        )
    course_code = course_code.strip().upper()
    if document_type not in ALLOWED_DOC_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Loại tài liệu không hợp lệ. Chỉ chấp nhận: {', '.join(ALLOWED_DOC_TYPES)}"
        )
    
    original_filename = document.filename or "unknown_file"
    extension = Path(original_filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Định dạng file không được phép"
        )
    
    content = await document.read()
    file_size = len(content)

    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="File tải lên không được rỗng"
        )

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, 
            detail="Kích thước file không được vượt quá 10 MB"
        )

    unique_filename = f"{uuid.uuid4()}{extension}"
    file_path = UPLOAD_FOLDER / unique_filename
    with open(file_path, "wb") as output_file:
        output_file.write(content)
    return {
        "success": True,
        "message": "Upload tài liệu thành công",
        "data": {
            "title": title,
            "course_code": course_code,
            "document_type": document_type,
            "description": description.strip(),
            "original_filename": original_filename,
            "saved_filename": unique_filename,
            "file_path": str(file_path),
        },
    }