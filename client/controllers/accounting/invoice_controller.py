from PySide6.QtCore import QObject, Signal
class InvoiceController(QObject):
    invoice_created = Signal()
    def __init__(self, model, view):
        super().__init__()
        self.model = model
        self.view = view

        self.view.create_invoice_requested.connect(self.create_invoice)

    @staticmethod
    def get_data(result):
        if not isinstance(result, dict):
            raise RuntimeError("Phản hồi từ Server không hợp lệ.")

        if not result.get("success"):
            raise RuntimeError(
                result.get("message") or "Thao tác thất bại."
            )

        return result.get("data") or {}

    def load_form_data(self):
        try:
            result = self.model.get_form_data()
            data = self.get_data(result)

            self.view.load_patients(data.get("patients", []))
            self.view.load_services(data.get("services", []))

        except Exception as exc:
            self.view.show_error(str(exc))

    def create_invoice(self, payload):
        try:
            if not payload.get("patient_id"):
                raise ValueError("Vui lòng chọn bệnh nhân.")

            if not payload.get("items"):
                raise ValueError("Vui lòng thêm ít nhất một dịch vụ.")

            self.view.set_busy(True)

            result = self.model.create_invoice(payload)
            data = self.get_data(result)

            self.view.show_success(data)
            self.view.clear_form()
            self.invoice_created.emit()

        except Exception as exc:
            self.view.show_error(str(exc))

        finally:
            self.view.set_busy(False)