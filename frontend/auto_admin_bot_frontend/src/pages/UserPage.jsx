import Header from "../components/Header"
import Button from "react-bootstrap/esm/Button";
import Card from 'react-bootstrap/Card';
import { AppContext } from "..";
import { useContext, useState } from "react";
import { getSubscriptions } from "../services/api/subscriptions";
import ListGroup from 'react-bootstrap/ListGroup';
import Modal from 'react-bootstrap/Modal';
import SubscriptionCard from "../components/Subscription";

const limits = (await getSubscriptions()).body

function UserPage(props) {
    const [showAllSubscriptions, setShowAllSubscriptions] = useState(false)
    const user = useContext(AppContext).user
    const subscriptions = Object.keys(limits).map(element => (user.subscription_level === element ? "" : <SubscriptionCard limits={limits} element={element}></SubscriptionCard>));
    return (
        <>
            <Header>
                <div className="d-flex justify-content-between align-items-center w-100">
                    <div className="d-flex align-items-center">
                        <Button variant="primary" as="a" href="/" className="me-3 btn-outline">Главная</Button>
                    </div>
                </div>
            </Header>
            <div className="container mb-2">
                {user.subscription_level ?
                    <SubscriptionCard element={user.subscription_level} limits={limits}></SubscriptionCard> 
                    :
                    <Card border="primary">
                        <Card.Header className="bg-primary" as="h3">
                            Нет активной подписки
                        </Card.Header>
                        <Card.Body>
                            <Card.Text>
                                Выберете подходящую для вас подписку и наслаждайтесь сервисом :)
                            </Card.Text>
                        </Card.Body>
                    </Card>
                }
            </div>
            <div className="text-center">
                <Button variant="primary" size="lg" onClick={() => { setShowAllSubscriptions(true) }}>
                    Тарифы
                </Button>
            </div>
            <Modal show={showAllSubscriptions} onHide={() => { setShowAllSubscriptions(false) }}>
                <Modal.Header closeButton>
                    <Modal.Title>Тарифы</Modal.Title>
                </Modal.Header>
                <Modal.Body>
                    <div className="row row-cols-1 g-2">
                        {subscriptions}
                    </div>
                </Modal.Body>
            </Modal>
        </>
    )
};

export default UserPage