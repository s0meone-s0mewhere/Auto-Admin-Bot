import { getDataFromEndpoint } from "./common";
import { auth } from "./auth"


class _UserManaging {
    baseUrl = '/api/user'
    async getUser() {
        const response = await auth.authorizedApiCall(this.baseUrl + "/info", { method: 'GET' });
        return {"status": response.status, "body": {...response.body, "subscription_exp": new Date(response.body["subscription_exp"]).toLocaleString()}}
    }

    async createUser(initData) {
        return await getDataFromEndpoint(this.baseUrl + '/create', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: `init_data=${encodeURIComponent(initData)}`
        });
    }
}

export const UserManaging = new _UserManaging();