from datetime import date


class AccountingDashboardController:
    """Controller xử lý nghiệp vụ tổng quan doanh thu."""

    def __init__(self, model, view):
        self.model = model
        self.view = view

        self.view.filter_requested.connect(
            self.load_dashboard
        )

    def load_dashboard(self, from_date, to_date):
        try:
            # Kiểm tra định dạng ngày
            start_date = date.fromisoformat(from_date)
            end_date = date.fromisoformat(to_date)

            if start_date > end_date:
                self.view.show_error(
                    "Ngày bắt đầu không được lớn hơn ngày kết thúc."
                )
                return

            self.view.set_loading(True)

            response = self.model.get_dashboard(
                from_date,
                to_date
            )

            if not response or not response.get("success"):
                message = (
                    response.get("message")
                    if response else "Không nhận được phản hồi từ Server."
                )
                self.view.show_error(message)
                return

            data = response.get("data") or {}

            self.view.display_dashboard(data)

        except ValueError:
            self.view.show_error("Ngày lọc không hợp lệ.")

        except Exception as exc:
            self.view.show_error(
                f"Không thể tải dữ liệu kế toán: {exc}"
            )

        finally:
            self.view.set_loading(False)