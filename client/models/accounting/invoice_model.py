class InvoiceModel:
    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_form_data(self):
        return self.socket_service.get_accounting_invoice_form_data()

    def create_invoice(self, payload):
        return self.socket_service.create_accounting_invoice(payload)