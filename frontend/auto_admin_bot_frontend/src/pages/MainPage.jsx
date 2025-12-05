import '../App.css';
import Header from '../components/Header';
import BotCard from '../components/BotCard';
import { useState, useContext, createContext, useEffect } from 'react';
import BotForm from "../components/BotForm";
import Modal from 'react-bootstrap/Modal';
import Button from "react-bootstrap/esm/Button";
import ModalHeader from "react-bootstrap/esm/ModalHeader";
import ModalTitle from "react-bootstrap/esm/ModalTitle";
import ModalBody from "react-bootstrap/esm/ModalBody";
import { AppContext } from '..';
import { BotManaging } from '../services/api/botManaging';
import { tg } from '..';

export const botContext = createContext();

// После обновления бота форма начинает работать некорректно, изменения отправляются без нажатия на кнопку "обновить" 

function MainPage(props) {
    const [allBots, setAllBots] = useState([]);
    const [showBotCreateModal, setShowBotCreateModal] = useState(false);
    const handleClose = () => setShowBotCreateModal(false);
    const handleShow = () => setShowBotCreateModal(true);
    const user = useContext(AppContext).user


    useEffect(() => {
        const fetchBots = async () => {
            try {
                const bots = (await BotManaging.getAllBots()).body;
                setAllBots(bots);
            } catch (error) {
                console.error("Ошибка при загрузке ботов:", error);
                setAllBots([]);
            }
        };

        fetchBots();
    }, []);
    console.log(allBots)
    const listBots = allBots.map(bot =>
        <div className='col mb-4' key={bot.id}>
            <BotCard botInfo={bot} allBots={allBots} setAllBots={setAllBots} onUpdate={(updatedBot) => {
                setAllBots(prev => prev.map(b => b.id === updatedBot.id ? updatedBot : b));
            }} />
        </div>
    );

    return (
        <>
            <botContext.Provider value={{ allBots, setAllBots }}>
                <Header>
                    <div className="d-flex justify-content-between align-items-center w-100">
                        <div className="d-flex align-items-center">
                            <Button variant="primary" onClick={handleShow} className="me-3" disabled={!(user.max_bots_count > allBots.length)} style={{ height: '38px', display: 'flex', alignItems: 'center' }}>
                                Новый бот
                            </Button>

                            <Button variant="outline-primary" as="a" href="#" className="me-3 btn-outline" style={{ height: '38px', display: 'flex', alignItems: 'center' }}>
                                <svg xmlns="http://www.w3.org/2000/svg" style={{ width: "1.5rem", height: "1.5rem" }} fill="currentColor" className="bi bi-info-lg" viewBox="0 0 16 16">
                                    <path d="m9.708 6.075-3.024.379-.108.502.595.108c.387.093.464.232.38.619l-.975 4.577c-.255 1.183.14 1.74 1.067 1.74.72 0 1.554-.332 1.933-.789l.116-.549c-.263.232-.65.325-.905.325-.363 0-.494-.255-.402-.704zm.091-2.755a1.32 1.32 0 1 1-2.64 0 1.32 1.32 0 0 1 2.64 0" />
                                </svg>
                            </Button>
                        </div>

                        <Button variant="primary" as="a" href="/user" style={{ height: '38px', display: 'flex', alignItems: 'center' }}>
                            Профиль
                            <img src={tg?.initDataUnsafe?.user?.photo_url || ""} className="rounded-circle img-fluid ms-2" style={{ width: "1.5rem", height: "1.5rem" }} />
                        </Button>
                    </div>
                </Header>
                <Modal show={showBotCreateModal} onHide={handleClose}>
                    <ModalHeader closeButton>
                        <ModalTitle>
                            Создание нового бота
                        </ModalTitle>
                    </ModalHeader>
                    <ModalBody>
                        <BotForm mode="create" allBots={allBots} setAllBots={setAllBots} handleClose={handleClose}></BotForm>
                    </ModalBody>
                </Modal>
                <div className='container'>
                    {listBots.length > 0 ? (
                        <div className='row row-cols-1'>
                            {listBots}
                        </div>
                    ) : (
                        <div className='text-center text-secondary'>
                        <h1>У вас пока нет добавленных ботов</h1>
                        {!user.subscription_level && (
                            <h2>Чтобы появилась возможность это сделать, оформите подписку в разделе "Профиль"</h2>
                        )}
                        </div>
                    )}
                </div>

            </botContext.Provider>
        </>
    );
}

export default MainPage;
