import { auth } from "./auth"

class _BotManaging {
    baseUrl = "/api/bot"
    // TODO: добавить обработку ошибок
    async getAllBots() {
        const response = await auth.authorizedApiCall(this.baseUrl + "/all", {method: 'GET'});
        
        // Обрабатываем каждый бот в массиве
        const processedBots = response.body.map(bot => ({
            ...bot,
            tasks: bot.tasks.map(task => {
                if (task.execution_time) {
                    const utcDate = new Date(`1970-01-01T${task.execution_time}Z`);
                    return {
                        ...task,
                        execution_time: utcDate.toLocaleTimeString('default', {
                            hour12: false, 
                            hour: '2-digit', 
                            minute: '2-digit'
                        })
                    };
                }
                return task;
            })
        }));
        
        return {
            "status": response.status, 
            "body": processedBots
        };
    }

    async createBot(body) {
        return auth.authorizedApiCall(this.baseUrl + "/create", {method: 'POST', body: JSON.stringify(body)})
    }

    async updateBot(id, body) {
        return auth.authorizedApiCall(this.baseUrl + "/update?" + new URLSearchParams({id: id}).toString(), {method: 'POST', body: JSON.stringify(body)})
    }

    async deleteBot(id) {
        return auth.authorizedApiCall(this.baseUrl + "/delete?" + new URLSearchParams({id: id}).toString(), {method: 'POST'})
    }
}

export const BotManaging = new _BotManaging();