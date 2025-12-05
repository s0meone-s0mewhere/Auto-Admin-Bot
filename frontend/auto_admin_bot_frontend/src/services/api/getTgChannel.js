import { auth } from "./auth"

const baseUrl = "/api/check-tg-channel" 

export default async function getTgChannelAvailability(name) {
    return auth.authorizedApiCall(baseUrl + `/?name=${name}`, {method: 'GET'})
}

