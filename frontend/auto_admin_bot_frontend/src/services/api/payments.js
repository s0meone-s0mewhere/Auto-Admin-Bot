import { auth } from "./auth"

class _Payments {
    baseUrl = "/api/payments"
    // TODO: добавить обработку ошибок
    async getInvoiceLink(subscription) {
        return auth.authorizedApiCall(this.baseUrl + "/get-invoice-link?" + new URLSearchParams({subscription: subscription}).toString(), {method: 'GET'})
    }

    async getPriceInfo(subscription) {
        let response = await auth.authorizedApiCall(this.baseUrl + "/price-info?" + new URLSearchParams({subscription: subscription}).toString(), {method: 'GET'});
        return {"status": response.status, "body": {...response.body, "exp_date": new Date(response.body["exp_date"]).toLocaleDateString()}}
    }
}

export const Payments = new _Payments();