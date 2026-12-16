"""C5 - Chủ phòng khám xem chi tiết và phê duyệt / từ chối đề xuất mua sắm."""
from PySide6.QtWidgets import QHBoxLayout, QMessageBox, QInputDialog, QTableWidget
from client.views.base.base_page import BasePage
from client.views.management.ui_helpers import PURCHASE_STATUS_LABELS, URGENCY_LABELS, format_currency, make_button, populate_table, selected_row_id, style_table

class OwnerPurchasePage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__("Phê duyệt đề xuất mua sắm", "Chỉ đề xuất được phê duyệt mới có thể chuyển tiếp sang bước mua sắm / nhập kho.", parent)
        self.controller=controller; self.requests=[]
        bar=QHBoxLayout(); refresh=make_button("Làm mới","secondary"); detail=make_button("Xem chi tiết","secondary"); approve=make_button("Phê duyệt","success"); reject=make_button("Từ chối","danger")
        refresh.clicked.connect(self.load_data); detail.clicked.connect(self.show_detail); approve.clicked.connect(lambda:self.review("APPROVED")); reject.clicked.connect(lambda:self.review("REJECTED"))
        for b in (refresh,detail,approve,reject):bar.addWidget(b)
        self.add_layout(bar)
        self.table=QTableWidget(); style_table(self.table,["Mã đề xuất","Vật tư","Số lượng","Dự toán","Mức độ","Người đề xuất","Trạng thái","Ngày tạo"]); self.add_content(self.table)
        self.load_data()
    def load_data(self):
        res=self.controller.get_purchase_requests({"status": "PENDING"})
        if not res["success"]: QMessageBox.warning(self,"Mua sắm",res["message"]); return
        self.requests=res["data"] or []
        rows=[[r.get("request_code"),r.get("item_name"),f"{r.get('requested_quantity',0)} {r.get('unit','')}",format_currency(r.get("total_estimated_cost",0)),URGENCY_LABELS.get(r.get("urgency"),r.get("urgency")),r.get("requester_name") or r.get("requester_username"),PURCHASE_STATUS_LABELS.get(r.get("status"),r.get("status")),str(r.get("created_at") or "")[:16]] for r in self.requests]
        populate_table(self.table,rows,[r.get("id") for r in self.requests])
    def selected(self):
        rid=selected_row_id(self.table); return next((r for r in self.requests if str(r.get("id"))==str(rid)),None)
    def show_detail(self):
        r=self.selected()
        if not r: QMessageBox.information(self,"Chi tiết","Hãy chọn đề xuất."); return
        QMessageBox.information(self,"Chi tiết đề xuất",f"Mã: {r.get('request_code')}\nVật tư: {r.get('item_name')}\nSố lượng: {r.get('requested_quantity')} {r.get('unit')}\nĐơn giá: {format_currency(r.get('estimated_unit_price',0))}\nTổng dự toán: {format_currency(r.get('total_estimated_cost',0))}\nLý do: {r.get('reason')}\nNgười đề xuất: {r.get('requester_name') or r.get('requester_username')}\nTrạng thái: {PURCHASE_STATUS_LABELS.get(r.get('status'),r.get('status'))}\nGhi chú duyệt: {r.get('review_note') or '—'}")
    def review(self,status):
        r=self.selected()
        if not r: QMessageBox.information(self,"Phê duyệt","Hãy chọn đề xuất."); return
        if r.get("status")!="PENDING": QMessageBox.information(self,"Phê duyệt","Chỉ đề xuất đang chờ duyệt mới được xử lý."); return
        label="Ghi chú phê duyệt (không bắt buộc):" if status=="APPROVED" else "Lý do từ chối (bắt buộc):"
        note,ok=QInputDialog.getText(self,"Xử lý đề xuất",label)
        if not ok:return
        if status=="REJECTED" and not note.strip(): QMessageBox.warning(self,"Từ chối","Phải nhập lý do từ chối."); return
        res=self.controller.review_purchase_request(r.get("id"),status,note.strip())
        if res["success"]: QMessageBox.information(self,"Thành công",res["message"]); self.load_data()
        else: QMessageBox.warning(self,"Không thành công",res["message"])
