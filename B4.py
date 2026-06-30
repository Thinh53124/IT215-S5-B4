"""
Phần 1: Phân tích & Đề xuất đa giải pháp

1. Phân tích Input/Output

- Input:
    product_id: int (đường dẫn URL)
    code: str
    name: str
    price: float
    stock: int

- Output thành công:
    - Cập nhật thông tin sản phẩm.
    - Trả về thông tin sản phẩm sau khi cập nhật.

- Output thất bại:
    - HTTP 404 nếu product_id không tồn tại.
    - HTTP 400 nếu code bị trùng với sản phẩm khác.
    - HTTP 422 nếu name rỗng, price <= 0 hoặc stock < 0
      (được Pydantic kiểm tra).

2. Đề xuất 2 giải pháp

Giải pháp 1: Duyệt list
- Duyệt danh sách products để tìm sản phẩm theo product_id.
- Nếu không tìm thấy thì báo lỗi.
- Tiếp tục duyệt danh sách để kiểm tra code có bị trùng với sản phẩm khác hay không.
- Nếu hợp lệ thì cập nhật dữ liệu.

Giải pháp 2: Dùng dict
- Chuyển products thành dictionary với key là id.
- Tra cứu sản phẩm theo id nhanh hơn.
- Kiểm tra trùng code bằng dictionary khác hoặc duyệt riêng.
- Phù hợp khi dữ liệu lớn và cần tìm kiếm nhiều lần.

Phần 2: So sánh & Lựa chọn giải pháp

Tiêu chí                  Giải pháp 1        Giải pháp 2
------------------------------------------------------------
Tốc độ tìm kiếm           Chậm hơn           Nhanh hơn
Bộ nhớ                    Ít                 Tốn hơn
Dễ hiểu                   Cao                Trung bình
Dễ bảo trì                Tốt                Tốt
Bối cảnh phù hợp          Dữ liệu nhỏ        Dữ liệu lớn

Kết luận:
Trong bài này nên chọn Giải pháp 1 (duyệt list) vì dữ liệu đơn giản,
dễ đọc, dễ cài đặt và phù hợp với yêu cầu bài toán.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

products = [
    {"id": 1, "code": "SP001", "name": "Keyboard", "price": 500000, "stock": 10},
    {"id": 2, "code": "SP002", "name": "Mouse", "price": 300000, "stock": 5}
]

class ProductUpdate(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)

@app.put("/products/{product_id}")
def update_product(product_id: int, product: ProductUpdate):
    current_product = None

    for p in products:
        if p["id"] == product_id:
            current_product = p
            break

    if current_product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    for p in products:
        if p["code"] == product.code and p["id"] != product_id:
            raise HTTPException(
                status_code=400,
                detail="Product code already exists"
            )

    current_product["code"] = product.code
    current_product["name"] = product.name
    current_product["price"] = product.price
    current_product["stock"] = product.stock

    return {
        "message": "Update product successfully",
        "data": current_product
    }