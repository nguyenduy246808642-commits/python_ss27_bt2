from abc import ABC, abstractmethod

class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, product_name, stock_quantity=0):
        self._product_code = product_code
        self._product_name = " ".join(product_name.split()).upper()
        self.__stock_quantity = stock_quantity

    @property
    def product_code(self):
        return self._product_code

    @property
    def product_name(self):
        return self._product_name

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    def _add_to_stock(self, amount):
        self.__stock_quantity += amount

    def _subtract_from_stock(self, amount):
        self.__stock_quantity -= amount

    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return int(self.stock_quantity + other.stock_quantity)

    def __lt__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity < other.stock_quantity

    @staticmethod
    def validate_product_code(product_code):
        if len(product_code) == 10 and product_code[:3].isalpha() and product_code[3:].isdigit():
            return True
        return False

    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name


class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, product_name, required_temperature, stock_quantity=0):
        super().__init__(product_code, product_name, stock_quantity)
        self.required_temperature = required_temperature

    def import_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng nhập kho phải lớn hơn 0.")
        self._add_to_stock(quantity)
        return self.stock_quantity

    def export_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng xuất kho phải lớn hơn 0.")
        total_deduction = quantity * 1.05
        if self.stock_quantity < total_deduction:
            raise ValueError(f"Không đủ hàng! Cần {total_deduction} đơn vị (gồm 5% hao hụt) nhưng chỉ có {self.stock_quantity}.")
        self._subtract_from_stock(total_deduction)
        return self.stock_quantity

    def apply_cooling_cost(self):
        return abs(self.required_temperature) * 3000


class HazardousProduct(BaseProduct):
    def __init__(self, product_code, product_name, max_safety_limit, stock_quantity=0):
        super().__init__(product_code, product_name, stock_quantity)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng nhập kho phải lớn hơn 0.")
        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError(f"Giao dịch thất bại! Vượt quá hạn mức an toàn (Tối đa: {self.max_safety_limit}).")
        self._add_to_stock(quantity)
        return self.stock_quantity

    def export_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("Số lượng xuất kho phải lớn hơn 0.")
        if self.stock_quantity < quantity:
            raise ValueError("Không đủ hàng hóa nguy hiểm để xuất.")
        self._subtract_from_stock(quantity)
        return self.stock_quantity


class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(self, product_code, product_name, required_temperature, max_safety_limit, stock_quantity=0):
        HazardousProduct.__init__(self, product_code, product_name, max_safety_limit, stock_quantity)
        ColdStorageProduct.__init__(self, product_code, product_name, required_temperature, stock_quantity)

    def import_stock(self, quantity):
        if self.stock_quantity + quantity > self.max_safety_limit:
            raise ValueError(f"Giao dịch thất bại! Vượt quá hạn mức an toàn (Tối đa: {self.max_safety_limit}).")
        return super().import_stock(quantity)

    def export_stock(self, quantity):
        return super().export_stock(quantity)


class FedExCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        return True

class DHLCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống DHL]: Xác thực vận đơn quốc tế cho {product.product_name}...")
        return True

def dispatch_to_carrier(carrier_agent, product, quantity):
    if not hasattr(carrier_agent, "ship_package") or not callable(getattr(carrier_agent, "ship_package")):
        raise AttributeError("Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật.")
    
    success = carrier_agent.ship_package(product, quantity)
    if success:
        product.export_stock(quantity)


def register_product(products):
    """Chức năng 1: Đăng ký mã hàng hóa mới"""
    print("\n--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
    print("1. Cold Storage Product (Hàng Đông Lạnh)")
    print("2. Hazardous Product (Hàng Nguy Hiểm)")
    print("3. Hybrid Premium Product (Hàng Lai Cao Cấp)")
    
    type_choice = input("Chọn loại sản phẩm (1-3): ").strip()
    if type_choice not in ["1", "2", "3"]:
        print("Lựa chọn loại sản phẩm không hợp lệ!")
        return None

    code = input("Nhập mã sản phẩm 10 ký tự: ").strip()
    if not BaseProduct.validate_product_code(code):
        print("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự (3 chữ, 7 số).")
        return None

    raw_name = input("Nhập tên sản phẩm: ")
    
    try:
        match type_choice:
            case "1":
                temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                product = ColdStorageProduct(code, raw_name, temp)
            case "2":
                limit = int(input("Nhập hạn mức lưu trữ tối đa an toàn: "))
                product = HazardousProduct(code, raw_name, limit)
            case "3":
                temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                limit = int(input("Nhập hạn mức lưu trữ tối đa an toàn: "))
                product = HybridPremiumProduct(code, raw_name, temp, limit)
        
        products.append(product)
        print(f"Đăng ký sản phẩm thành công!\nTên sản phẩm: {product.product_name}")
        return product
    except ValueError as e:
        print(f"Lỗi nhập liệu cấu hình: {e}")
        return None


def display_product_info(current_product):
    """Chức năng 2: Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)"""
    if not current_product:
        print("Lỗi: Hệ thống chưa có sản phẩm nào đang hoạt động (Active)!")
        return
    
    print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
    print(f"Loại sản phẩm: {type(current_product).__name__}")
    print(f"Chuỗi kho: {current_product.warehouse_name}")
    print(f"Mã sản phẩm: {current_product.product_code}")
    print(f"Tên sản phẩm: {current_product.product_name}")
    print(f"Số lượng tồn kho: {current_product.stock_quantity} đơn vị")
    
    match current_product:
        case ColdStorageProduct():
            print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
        case HazardousProduct():
            print(f"Hạn mức an toàn tối đa: {current_product.max_safety_limit} đơn vị")
    
    if isinstance(current_product, HybridPremiumProduct):
        print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
        print(f"Hạn mức an toàn tối đa: {current_product.max_safety_limit} đơn vị")

    print("\nDanh sách thứ tự kế thừa MRO:")
    print(" -> ".join([cls.__name__ for cls in type(current_product).__mro__]))


def execute_transaction(current_product):
    """Chức năng 3: Giao dịch Nhập / Xuất kho (Đa hình)"""
    if not current_product:
        print("Lỗi: Chưa có sản phẩm active để thực hiện giao dịch!")
        return

    print("\n--- GIAO DỊCH NHẬP / XUẤT KHO ---")
    print("1. Nhập kho")
    print("2. Xuất kho")
    action = input("Chọn giao dịch (1-2): ").strip()
    
    try:
        qty = float(input("Nhập số lượng giao dịch: "))
        match action:
            case "1":
                current_product.import_stock(qty)
                print(f"Nhập kho thành công! Tồn kho hiện tại: {current_product.stock_quantity}")
            case "2":
                if isinstance(current_product, ColdStorageProduct):
                    print(f"Số lượng yêu cầu: {qty} đơn vị")
                    print(f"Số lượng hao hụt bảo quản (5%): {qty * 0.05} đơn vị")
                    print(f"Tổng số lượng khấu trừ trong kho: {qty * 1.05} đơn vị")
                current_product.export_stock(qty)
                print(f"Xuất kho thành công! Tồn kho hiện tại: {current_product.stock_quantity}")
            case _:
                print("Lựa chọn giao dịch không đúng.")
    except ValueError as e:
        print(f"Giao dịch thất bại! Chi tiết: {e}")


def check_storage_costs(current_product):
    """Chức năng 4: Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội"""
    if not current_product:
        print("Lỗi: Chưa chọn sản phẩm hoạt động!")
        return

    if isinstance(current_product, ColdStorageProduct):
        print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
        print(f"Số lượng tồn kho hiện tại: {current_product.stock_quantity} đơn vị")
        print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
        cost = current_product.apply_cooling_cost()
        print(f"Chi phí làm lạnh phát sinh trong ngày: +{cost:,.0f} VND")
    else:
        print("Tính năng không hỗ trợ: Sản phẩm này không thuộc nhóm lưu trữ đông lạnh.")


def merge_and_compare_products(current_product, products):
    """Chức năng 5: Kiểm tra tính năng gộp lô hàng & So sánh tồn kho (Overloading)"""
    if not current_product or len(products) < 2:
        print("Hệ thống cần ít nhất 2 sản phẩm trong danh sách để so sánh/gộp lô hàng.")
        return

    print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHO (OPERATOR OVERLOADING) ---")
    print(f"Sản phẩm hiện tại (A): {current_product.product_name} (Tồn kho: {current_product.stock_quantity})")
    print("Chọn sản phẩm đối ứng (B) từ danh sách:")
    for idx, prod in enumerate(products):
        print(f"[{idx}] Mã: {prod.product_code} | Tên: {prod.product_name} (Tồn kho: {prod.stock_quantity})")
    
    try:
        target_idx = int(input("Nhập số thứ tự sản phẩm đối ứng: "))
        if not (0 <= target_idx < len(products)):
            print("Lựa chọn nằm ngoài danh sách.")
            return
        
        target_product = products[target_idx]
        
        if current_product < target_product:
            print("[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A ÍT HƠN tồn kho sản phẩm B.")
        else:
            print("[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A KHÔNG ÍT HƠN tồn kho sản phẩm B.")
 
        total_qty = current_product + target_product
        print(f"[Kết quả Tổng hợp (__add__)]: Tổng số lượng tồn kho của cả 2 mã sản phẩm là: {total_qty} đơn vị.")

        print("\n[Thử nghiệm Bẫy dữ liệu 3]: Cộng đối tượng với một Chuỗi (String)...")
        bad_add = current_product + "Invalid Type"
        if bad_add == NotImplemented:
            print("-> Bẫy lỗi 3 thành công! Trả về 'NotImplemented' một cách chính xác.")
    except ValueError:
        print("Vui lòng nhập số thứ tự là số nguyên hợp lệ.")


def coordinate_shipping(current_product):
    """Chức năng 6: Điều phối vận chuyển qua Đối tác thứ ba (Duck Typing)"""
    if not current_product:
        print("Lỗi: Chưa cấu hình sản phẩm hoạt động!")
        return

    print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
    print("1. Vận chuyển qua đối tác FedEx")
    print("2. Vận chuyển qua đối tác DHL")
    print("3. Thử nghiệm đối tác lỗi kỹ thuật (Không có hàm ship_package)")
    
    carrier_choice = input("Chọn đối tác vận chuyển (1-3): ").strip()
    
    match carrier_choice:
        case "1":
            agent = FedExCarrier()
        case "2":
            agent = DHLCarrier()
        case "3":
            class BrokenCarrier: pass
            agent = BrokenCarrier()
        case _:
            print("Lựa chọn đối tác không đúng.")
            return
    
    try:
        ship_qty = float(input("Nhập số lượng hàng hóa bàn giao: "))
        dispatch_to_carrier(agent, current_product, ship_qty)
        print("Xác thực đối tác bằng Duck Typing thành công!")
        print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {ship_qty} đơn vị.")
        print(f"Số lượng tồn kho cập nhật: {current_product.stock_quantity} đơn vị.")
    except Exception as e:
        print(f"LỖI HỆ THỐNG (Bẫy lỗi 4): {e}")


def main():
    products = []
    current_product = None

    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
        print("1. Đăng ký mã hàng hóa mới (Chọn loại sản phẩm)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nhập / Xuất kho (Đa hình)")
        print("4. Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội")
        print("5. Kiểm tra tính năng gộp lô hàng & So sánh tồn kho (Overloading)")
        print("6. Điều phối vận chuyển qua Đối tác thứ ba (Duck Typing)")
        print("7. Thoát chương trình")
        print("==========================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()

        match choice:
            case "1":
                result = register_product(products)
                if result:
                    current_product = result
            case "2":
                display_product_info(current_product)
            case "3":
                execute_transaction(current_product)
            case "4":
                check_storage_costs(current_product)
            case "5":
                merge_and_compare_products(current_product, products)
            case "6":
                coordinate_shipping(current_product)
            case "7":
                print("\nCảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
                break
            case _:
                print("Chức năng không hợp lệ, vui lòng nhập số từ 1 đến 7.")


if __name__ == "__main__":
    main()