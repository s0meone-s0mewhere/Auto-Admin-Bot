import { getDataFromEndpoint } from "./common";

export async function getSubscriptions() {
    const response = await getDataFromEndpoint("/api/subscriptions/", {method: 'GET'})   
    const body = await response.json();
    return {status: response.status, body: body}; 
}
