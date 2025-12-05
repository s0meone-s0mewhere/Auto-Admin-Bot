import { getDataFromEndpoint } from "./common"
import { UserManaging } from "./userManaging"

const tg = window.Telegram.WebApp;

function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

class AuthService {
    constructor() {
        this.token = localStorage.getItem('telegramAccessToken');
        this.max_auth_retries = 15;
        this.max_api_retries = 3;
        this.auth_retries = 0;
    }

    async isTokenExpiredHandler () {
        if (this.token) {
            let payload = JSON.parse(atob(this.token.split(".")[1]));
            if (payload.exp < Math.floor(Date.now() / 1000)) {
                await this.authenticate();
            }
            console.log(payload, Math.floor(Date.now() / 1000));
        }
    }
    async getToken(initData) {
        try {
            const response = await getDataFromEndpoint('/api/auth/token', {
                method: 'POST', 
                headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                body: new URLSearchParams({init_data: initData})
            });
            
            const body = await response.json();
            return {body, status: response.status};
        } catch (error) {
            console.error('Token request failed:', error);
            return {body: {detail: 'Network error'}, status: 0};
        }
    }

    async authenticate() {
        const initData = tg.initData;
        
        for (let i = 0; i < this.max_auth_retries; i++) {
            try {
                const tokenResponse = await this.getToken(initData); 
                console.log("Auth attempt:", i, "Status:", tokenResponse.status, "Token:", tokenResponse.body.access_token);
                
                if (tokenResponse.status === 200 && tokenResponse.body.access_token) {
                    this.token = tokenResponse.body.access_token;
                    localStorage.setItem('telegramAccessToken', this.token);
                    this.auth_retries = 0; // Сбрасываем счетчик при успехе
                    return true;
                } else if (tokenResponse.body.detail === "no user found") {
                    console.log("Creating new user...");
                    await UserManaging.createUser(initData);
                    continue;
                }
            } catch (error) {
                console.error("Auth error:", error);
                await sleep(5000);
            }
        }
        
        this.auth_retries = 0;
        throw new Error('Too much auth retries');
    }
    
    async authorizedApiCall(url, options = {}) {
        let retries = 0;
        
        while (retries < this.max_api_retries) {
            try {
                // Если токена нет или предыдущая попытка провалилась - аутентифицируемся
                if (!this.token) {
                    console.log("1");
                    await this.authenticate();
                }

                await this.isTokenExpiredHandler();
                
                const response = await getDataFromEndpoint(url, { 
                    ...options,
                    headers: {
                        'Authorization': `Bearer ${this.token}`,
                        'Content-Type': 'application/json',
                        ...options.headers
                    }
                });
                
                // Если успех - возвращаем ответ
                if (response.status !== 401) {
                    console.log("2");
                    const body = await response.json();
                    return {status: response.status, body: body};
                }
                console.log("3");
                // Если 401 - очищаем токен и пробуем снова
                console.log("Token expired, re-authenticating...");
                this.token = null;
                localStorage.removeItem('telegramAccessToken');
                retries++;
                
            } catch (error) {
                console.error("API call error:", error);
                
                // Если ошибка сети или другая - пробуем снова
                if (retries < this.max_api_retries - 1) {
                    await sleep(2000);
                    retries++;
                } else {
                    throw error;
                }
            }
        }
        
        throw new Error('Max API retries exceeded');
    }
}

export const auth = new AuthService();