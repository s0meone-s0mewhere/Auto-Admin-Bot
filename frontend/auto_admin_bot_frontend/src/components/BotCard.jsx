import React, { useEffect } from "react";
import { useState } from "react";
import BotForm from "./BotForm";
import Toast from 'react-bootstrap/Toast';
import Button from 'react-bootstrap/Button';
import ToastContainer from 'react-bootstrap/ToastContainer';
import ToastBody from "react-bootstrap/esm/ToastBody";
import Modal from 'react-bootstrap/Modal';
import ModalHeader from "react-bootstrap/esm/ModalHeader";
import ModalTitle from "react-bootstrap/esm/ModalTitle";
import ModalBody from "react-bootstrap/esm/ModalBody";
import { BotManaging } from "../services/api/botManaging";

function BotCard(props) {
    const initialBotInfo = props.botInfo;
    const [bot, setBot] = useState(initialBotInfo);
    const [showSuccessToast, setShowSuccessToast] = useState(false);
    const [showDeleteModal, setShowDeleteModal] = useState(false);
    const [deleteToggle, setDeleteToggle] = useState(false);
    
    useEffect(() => {
        const deleteBot = async () => {
            await BotManaging.deleteBot(bot.id)
            props.setAllBots((await BotManaging.getAllBots()).body);
            setShowDeleteModal(false);
            setDeleteToggle(false);
        };

        if (deleteToggle) {
            deleteBot();
        }

    }, [deleteToggle])

    const listTrackedChanels = bot.tracked_channels.map(channel =>
        <span key={channel.id} className="badge text-bg-secondary me-1">{channel.channel_unique_name}</span>
    );

    const listTimestamps = bot.tasks.map(task =>
        <span key={task.id} className="badge text-bg-secondary me-1">{task.execution_time}</span>
    );
  

    return (
        <>
        <ToastContainer position="bottom-end" className="position-fixed bottom-0 end-0 p-3" style={{ zIndex: 9999 }}>
            <Toast onClose={() => setShowSuccessToast(false)} show={showSuccessToast} delay={3000} autohide={true}>
                <Toast.Header>
                    <strong>Успех</strong>
                </Toast.Header>
                <ToastBody>
                    Данные успешно изменены
                </ToastBody>
                    
            </Toast>
        </ToastContainer>
        <Modal show={showDeleteModal} onHide={() => {setShowDeleteModal(false)}}>
            <ModalHeader closeButton>
                <ModalTitle>
                    Удалить бота?
                </ModalTitle>
            </ModalHeader>
            <ModalBody>
                <button type="button" className="btn btn-danger m-2" onClick={() => {setDeleteToggle(true)}}>Удалить</button>
                <button type="button" className="btn btn-success m-2" onClick={() => {setShowDeleteModal(false)}}>Отмена</button>
            </ModalBody>
        </Modal>
        <div className="card">
            <ul className="card-header nav nav-pills mb-3" id="pills-tab" role="tablist">
                <li className="nav-item" role="presentation">
                    <button className="nav-link active" id={`bot-${bot.id}-info-tab`} data-bs-toggle="pill" data-bs-target={`#bot-${bot.id}-info`} type="button" role="tab" aria-controls={`bot-${bot.id}-info`} aria-selected="true">
                        Информация
                    </button>
                </li>
                <li className="nav-item" role="presentation">
                    <button className="nav-link" id={`bot-${bot.id}-update-tab`} data-bs-toggle="pill" data-bs-target={`#bot-${bot.id}-update`} type="button" role="tab" aria-controls={`bot-${bot.id}-update`} aria-selected="false">
                        Обновить
                    </button>
                </li>
                <li className="nav-item">
                    <button className="nav-link " type="button" onClick={() => {setShowDeleteModal(true)}} role="tab">
                        Удалить
                    </button>
                </li>
            </ul>
            <div className="tab-content">
                <div className="tab-pane fade show active" id={`bot-${bot.id}-info`} role="tabpanel" aria-labelledby={`bot-${bot.id}-info-tab`} tabIndex="0">
                    <ul className="list-group list-group-flush">
                        <li className="list-group-item"><h1>{bot.administrated_channel_name}</h1></li>
                        <li className="list-group-item">Активен: {bot.is_active ? 
                            <svg xmlns="http://www.w3.org/2000/svg" fill="#ffffff" className="bi bi-check" viewBox="0 0 16 16" style={{ width: '1.5em', height: '1.5em', verticalAlign: 'middle' }}>
                                <path d="M10.97 4.97a.75.75 0 0 1 1.07 1.05l-3.99 4.99a.75.75 0 0 1-1.08.02L4.324 8.384a.75.75 0 1 1 1.06-1.06l2.094 2.093 3.473-4.425z"/>
                            </svg> : 
                            <svg xmlns="http://www.w3.org/2000/svg" fill="#ffffff" className="bi bi-x" viewBox="0 0 16 16" style={{ width: '1.5em', height: '1.5em', verticalAlign: 'middle' }}>
                                <path d="M4.646 4.646a.5.5 0 0 1 .708 0L8 7.293l2.646-2.647a.5.5 0 0 1 .708.708L8.707 8l2.647 2.646a.5.5 0 0 1-.708.708L8 8.707l-2.646 2.647a.5.5 0 0 1-.708-.708L7.293 8 4.646 5.354a.5.5 0 0 1 0-.708"/>
                            </svg>
                            }
                        </li>
                        <li className="list-group-item">Администратор в канале: {bot.administrated_channel_id ? 
                            <svg xmlns="http://www.w3.org/2000/svg" fill="#ffffff" className="bi bi-check" viewBox="0 0 16 16" style={{ width: '1.5em', height: '1.5em', verticalAlign: 'middle' }}>
                                <path d="M10.97 4.97a.75.75 0 0 1 1.07 1.05l-3.99 4.99a.75.75 0 0 1-1.08.02L4.324 8.384a.75.75 0 1 1 1.06-1.06l2.094 2.093 3.473-4.425z"/>
                            </svg> : 
                            <svg xmlns="http://www.w3.org/2000/svg" fill="#ffffff" className="bi bi-x" viewBox="0 0 16 16" style={{ width: '1.5em', height: '1.5em', verticalAlign: 'middle' }}>
                                <path d="M4.646 4.646a.5.5 0 0 1 .708 0L8 7.293l2.646-2.647a.5.5 0 0 1 .708.708L8.707 8l2.647 2.646a.5.5 0 0 1-.708.708L8 8.707l-2.646 2.647a.5.5 0 0 1-.708-.708L7.293 8 4.646 5.354a.5.5 0 0 1 0-.708"/>
                            </svg>
                            }
                        </li>
                        <li className="list-group-item">Отслеживаемые каналы: {listTrackedChanels}</li>
                        <li className="list-group-item">Время написания постов: {listTimestamps}</li>
                    </ul>
                </div>
                <div className="tab-pane fade" id={`bot-${bot.id}-update`} role="tabpanel" tabIndex="0">
                    <BotForm mode="update" bot={bot} allBots={props.allBots} setAllBots={props.setAllBots} setBot={setBot} showSuccessToast={showSuccessToast} setShowSuccessToast={setShowSuccessToast}></BotForm>
                </div>
            </div>
        </div>
    </>
    )
}

export default BotCard;