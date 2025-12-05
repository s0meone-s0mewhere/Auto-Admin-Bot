import Button from "react-bootstrap/esm/Button";
import Card from 'react-bootstrap/Card';
import { AppContext } from "..";
import { useContext, useEffect, useState } from "react";
import ListGroup from 'react-bootstrap/ListGroup';
import { Payments } from "../services/api/payments";
import { UserManaging } from "../services/api/userManaging";
import { tg } from "..";

function SubscriptionCard(props) {
    const user = useContext(AppContext).user
    const setUser = useContext(AppContext).setUser
    const element = props.element
    const limits = props.limits
    const [activeTab, setActiveTab] = useState(`${element}-info-tab`);
    const [paymentsProcessing, setPaymentsProcessing] = useState(false)
    // const [invoiceLink, setInvoiceLink] = useState("")
    const [priceInfo, setPriceInfo] = useState({})
    // Функция для переключения между вкладками
    const switchToTab = (tabId) => {
        setActiveTab(tabId);
    }

    useEffect(() => {
        const load = async () => {
            setPriceInfo((await Payments.getPriceInfo(element)).body);
        }

        load();
    }, [element])

    // Получение ссылки на инвойс
    const getInvoiceLink = async () => {
        try {
            setPaymentsProcessing(true);
            const response = await Payments.getInvoiceLink(element);
            // setInvoiceLink(response.body);
            return response.body;
        } catch (error) {
            console.error('Ошибка при получении ссылки на оплату:', error);
            tg.showAlert('Не удалось загрузить платежную форму');
            return null;
        } finally {
            setPaymentsProcessing(false);
        }
    }

    // Функция для открытия инвойса
    const openInvoice = async () => {
       
        // Получаем ссылку на инвойс
        const link = await getInvoiceLink();
        if (!link) return;

        // Открываем инвойс и обрабатываем результат
        tg.openInvoice(link, (status) => {
            console.log('Статус платежа:', status);
            
            switch (status) {
                case 'paid':
                    // Платеж успешен
                    tg.showPopup({
                        title: 'Успех!',
                        message: 'Подписка успешно активирована!'
                    }, () => {
                        // Обновляем данные пользователя после успешной оплаты
                        updateUserData();
                        // Возвращаемся на вкладку информации
                        switchToTab(`${element}-info-tab`);
                    });
                    break;
                    
                case 'failed':
                    tg.showAlert('Произошла ошибка при оплате. Попробуйте еще раз.');
                    break;
                    
                case 'cancelled':
                    // Пользователь отменил платеж - ничего не делаем
                    console.log('Пользователь отменил платеж');
                    break;
                    
                default:
                    console.warn('Неизвестный статус платежа:', status);
            }
        });
    }

    // Функция для обновления данных пользователя после оплаты
    const updateUserData = async () => {
        try {
            const response = await UserManaging.getUser();
            setUser(response.body);
        } catch (error) {
            console.error('Ошибка при обновлении данных пользователя:', error);
        }
    }

    return <>
        <div className="col">
            <Card border={user.subscription_level === element ? "success" : "secondary"}>
                <Card.Header className={user.subscription_level === element ? "bg-success" : "bg-primary"}>
                    {element} {user.subscription_level === element ? "(Активна)" : ""}
                </Card.Header>
                <Card.Body>
                    {/* Скрытые вкладки навигации */}
                    <ul className="nav nav-tabs d-none" id={`${element}-tablist`} role="tablist">
                        <li className="nav-item" role="presentation">
                            <button className="nav-link active" id={`${element}-info-tab`} data-bs-toggle="tab" data-bs-target={`#${element}-info`} type="button" role="tab" aria-controls={`${element}-info`} aria-selected="true">
                                Info
                            </button>
                        </li>
                        <li className="nav-item" role="presentation">
                            <button className="nav-link" id={`${element}-pay-tab`} data-bs-toggle="tab" data-bs-target={`#${element}-pay`} type="button" role="tab" aria-controls={`${element}-pay`} aria-selected="false">
                                Pay
                            </button>
                        </li>
                    </ul>

                    {/* Содержимое вкладок */}
                    <div className="tab-content" id={`${element}-tabContent`}>
                        {/* Вкладка с информацией */}
                        <div className={`tab-pane fade ${activeTab === `${element}-info-tab` ? 'show active' : ''}`} id={`${element}-info`} role="tabpanel" aria-labelledby={`${element}-info-tab`} tabIndex="0">
                            <h4 className="card-title">Информация о подписке</h4>
                            <p className="card-text">
                                Ограничения:
                            </p>
                            <ListGroup className="list-group-flush">
                                <ListGroup.Item>Боты: {limits[element].max_bots_count}</ListGroup.Item>
                                <ListGroup.Item>Посты в день: {limits[element].daily_posts_max_count}</ListGroup.Item>
                                <ListGroup.Item>Отслеживаемые каналы у каждого бота: {limits[element].max_bot_channels}</ListGroup.Item>
                                {user.subscription_level === element ? 
                                    <ListGroup.Item>Дата истечения подписки: {user.subscription_exp}</ListGroup.Item>
                                : 
                                    <ListGroup.Item>Дата истечения подписки после перехода: {priceInfo.exp_date}</ListGroup.Item>
                                }
                                
                                <ListGroup.Item variant="primary">Цена: {limits[element].price_stars}/30 дней</ListGroup.Item>
                                {user.subscription_level === element ? "" : <ListGroup.Item>Сумма доплаты {priceInfo.surcharge}</ListGroup.Item>}
                            </ListGroup>
                            <div className="d-flex justify-content-center">
                                <Button className="mt-3" onClick={() => switchToTab(`${element}-pay-tab`)}>
                                    {user.subscription_level === element ? "Продлить" : "Перейти"}
                                </Button>
                            </div>
                        </div>
                        
                        {/* Вкладка с оплатой */}
                        <div className={`tab-pane fade ${activeTab === `${element}-pay-tab` ? 'show active' : ''}`} id={`${element}-pay`} role="tabpanel" aria-labelledby={`${element}-pay-tab`} tabIndex="0">
                            <h4 className="card-title">Оплата подписки</h4>
                            <p className="card-text">
                                Выбран тариф: <strong>{element}</strong><br/>
                                Стоимость: <strong>{limits[element].price_stars} звёзд</strong><br/>
                                Срок действия: 30 дней
                            </p>
                            <div className="d-flex gap-2">
                                <Button variant="outline-primary" onClick={() => switchToTab(`${element}-info-tab`)}>
                                    <i className="bi bi-arrow-left"></i> Назад
                                </Button>
                                <Button 
                                    variant="primary" 
                                    onClick={openInvoice}
                                    disabled={paymentsProcessing}
                                >
                                    {paymentsProcessing ? (
                                        <>
                                            <span className="spinner-border spinner-border-sm me-2" role="status"></span>
                                            Загрузка...
                                        </>
                                    ) : (
                                        'Оплатить звёздами'
                                    )}
                                </Button>
                            </div>
                        </div>
                    </div>
                </Card.Body>
            </Card>
        </div>
    </>
}

export default SubscriptionCard