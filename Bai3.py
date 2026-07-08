#Phân tích:
# - Input API nhận dữ liệu JSON gồm:
# {
#   "student_id": 1,
#   "course_id": 2
# }
# - Output khi thành công trả về: + HTTP 201 Created 
#                                 + Trả về phiếu đăng kí vừa được tạo
# - Output khi thất bại trả về:   + Thông báo không tồn tại học viên/khóa học
#                                 + Thông báo đăng kí trùng hoặc khóa học đã đầy
# - Đề xuất giải pháp các bước xử lý:
#     + Nhận dữ liệu student_id và course_id từ request.
#     + Kiểm tra học viên có tồn tại hay không.
#     + Kiểm tra khóa học có tồn tại hay không.
#     + Kiểm tra học viên đã đăng ký khóa học này chưa.
#     + Đếm số lượng học viên đã đăng ký khóa học.
#     + So sánh với capacity của khóa học.
#     + Nếu còn chỗ, tạo phiếu đăng ký mới.
#     + Trả về HTTP 201 Created cùng thông tin đăng ký
#Phần code:
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

students = [
    {"id": 1, "name": "Nguyen Van A"},
    {"id": 2, "name": "Tran Thi B"},
    {"id": 3, "name": "Le Van C"}
]

courses = [
    {"id": 1, "name": "FastAPI Basic", "capacity": 2},
    {"id": 2, "name": "Python OOP", "capacity": 2}
]

registrations = [
    {"id": 1, "student_id": 1, "course_id": 1},
    {"id": 2, "student_id": 2, "course_id": 1}
]

class Registration(BaseModel):
    student_id: int
    course_id: int

@app.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(registration: Registration):
    student = next(
        (student for student in students if student["id"] == registration.student_id),
        None
    )
    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    course = next(
        (c for c in courses if c["id"] == registration.course_id),
        None
    )
    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )
    for reg in registrations:
        if (
            reg["student_id"] == registration.student_id
            and reg["course_id"] == registration.course_id
        ):
            raise HTTPException(
                status_code=400,
                detail="Student already registered this course"
            )
    total = 0
    for reg in registrations:
        if reg["course_id"] == registration.course_id:
            total += 1

    if total >= course["capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Course is full"
        )

    new_registration = {
        "id": len(registrations) + 1,
        "student_id": registration.student_id,
        "course_id": registration.course_id
    }

    registrations.append(new_registration)

    return new_registration