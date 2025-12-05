export async function getDataFromEndpoint(url, options) {  
    const config = {
        ...options,
        headers: {
            'Content-Type': 'application/json',
            ...options.headers,
        }
    };
    
    const response = await fetch(url, config);
    return response;
         
}