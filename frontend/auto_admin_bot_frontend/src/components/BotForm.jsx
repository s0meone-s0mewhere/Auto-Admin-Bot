import { useState, useEffect, useContext } from "react";
import Dropdown from 'react-bootstrap/Dropdown';
import { AppContext } from "..";
import { BotManaging } from "../services/api/botManaging";
import getTgChannelAvailability from "../services/api/getTgChannel";

function getChannelUniqueName(url) {
    let match = url.match(/^(?:(?:https?:\/\/)?t\.me\/|@)?([A-Za-z0-9_+-]+)$/); // add +- 
    return match ? match[1] : null
}

async function checkChannelAvailability(channelName) {
    try {
        const response = await getTgChannelAvailability(channelName);
        console.log("A")
        return response.status === 200 && response.body === "channel found";
    } catch (error) {
        console.log("B")
        return false;
    }
}

function BotForm(props) {
    if (!['create', 'update'].includes(props.mode)) {
        throw Error("mode is not specified");
    }

    let initialBotInfo;
    if (props.mode === 'update') {
        initialBotInfo = props.bot
    } else {
        initialBotInfo = {
            is_active: true,
            tracked_channels: [],
            tasks: [],
            administrated_channel_name: ''
        };
    }
    const user = useContext(AppContext).user

    const [saveBotToggler, setSaveBotToggler] = useState(false);
    const [savedBot, setSavedBot] = useState(initialBotInfo);
    const [notSavedBot, setNotSavedBot] = useState(initialBotInfo);
    const [newChannel, setNewChannel] = useState('');
    const [newTask, setNewTask] = useState('');
    const [showChannelDropdown, setShowChannelDropdown] = useState(false);
    const [showTaskDropdown, setShowTaskDropdown] = useState(false);
    const [invalidChannelName, setInvalidChannelName] = useState(false);
    const [channelAvailabilityError, setChannelAvailabilityError] = useState(false);
    const [checkingChannel, setCheckingChannel] = useState(false);
    const [wasValidated, setWasValidated] = useState(false);
    const [touchedAdministratedChannel, setTouchedAdministratedChannel] = useState(false);
    const [isValidated, setIsValidated] = useState({
        administratedChannelName: { "isValid": true, "msg": "" },
        trackedChannels: { "isValid": true, "msg": "" },
        tasks: { "isValid": true, "msg": "" }
    });

    useEffect(() => {
        let administratedChannelName = getChannelUniqueName(notSavedBot.administrated_channel_name)
        let administratedChannelNameStatus = true;
        let administratedChannelNameMsg = "";

        // Валидация для администрируемого канала применяется только в режиме создания
        if (props.mode === 'create') {
            administratedChannelNameStatus = !!(notSavedBot.administrated_channel_name.trim() && administratedChannelName);

            if (!notSavedBot.administrated_channel_name.trim()) {
                administratedChannelNameMsg = "Поле обязательно для заполнения";
            } else if (!administratedChannelName) {
                administratedChannelNameMsg = "Введено неверное имя канала";
            }
        }

        const newIsValidated = {
            administratedChannelName: {
                "isValid": administratedChannelNameStatus,
                "msg": administratedChannelNameMsg
            },
            trackedChannels: {
                "isValid": notSavedBot.tracked_channels.length > 0 &&
                    !notSavedBot.tracked_channels.some(channel => channel.invalid),
                "msg": notSavedBot.tracked_channels.length === 0 ? "Добавьте хотя бы один канал" :
                    notSavedBot.tracked_channels.some(channel => channel.invalid) ? "Удалите невалидные каналы" : ""
            },
            tasks: {
                "isValid": notSavedBot.tasks.length > 0,
                "msg": "Добавьте хотя бы одно время"
            },
        };
        setIsValidated(newIsValidated);
    }, [notSavedBot, props.mode]);

    useEffect(() => {
        const createAction = async (botDataToSend) => {
            await BotManaging.createBot(botDataToSend)
            props.setAllBots((await BotManaging.getAllBots()).body);
        };

        const updateAction = async (botDataToSend) => {
            await BotManaging.updateBot(notSavedBot.id, botDataToSend);
            props.setAllBots((await BotManaging.getAllBots()).body);
        }
        if (saveBotToggler) {
            let botDataToSend = {
                ...notSavedBot,
                tracked_channels: notSavedBot.tracked_channels.map(({ invalid, ...channel }) => channel),
                tasks: notSavedBot.tasks.map(task => {
                    if (task.execution_time) {
                        return {
                            ...task,
                            execution_time: `${task.execution_time}${new Date().toString().match(/([-\+][0-9]+)\s/)[1]}`
                        };
                    }
                    return task;
                })
            }
            if (props.mode === "create") {
                createAction(botDataToSend);
            } else if (props.mode === "update") {
                updateAction(botDataToSend);
            }
            setSaveBotToggler(false)
        }

    }, [saveBotToggler, props.mode, notSavedBot])

    const removeChannel = (index) => {
        const updatedChannels = [...notSavedBot.tracked_channels];
        updatedChannels.splice(index, 1);
        setNotSavedBot(prev => ({ ...prev, tracked_channels: updatedChannels }));
    };

    const addChannel = async () => {
        let name = newChannel.trim()
        if (name) {
            const clearName = getChannelUniqueName(name);
            if (clearName) {
                setCheckingChannel(true);
                setChannelAvailabilityError(false);

                const isAvailable = await checkChannelAvailability(clearName);

                if (isAvailable) {
                    const newChannelObj = {
                        id: Date.now(),
                        channel_unique_name: clearName,
                    };
                    setNotSavedBot(prev => ({
                        ...prev,
                        tracked_channels: [...prev.tracked_channels, newChannelObj]
                    }));
                    setNewChannel('');
                    setShowChannelDropdown(false);
                    setInvalidChannelName(false);
                } else {
                    setChannelAvailabilityError(true);
                }
                setCheckingChannel(false);
            } else {
                setInvalidChannelName(true);
            }
        }
    };

    const removeTask = (index) => {
        const updatedTasks = [...notSavedBot.tasks];
        updatedTasks.splice(index, 1);
        setNotSavedBot(prev => ({ ...prev, tasks: updatedTasks }));
    };

    const addTask = () => {
        if (newTask) {
            const newTaskObj = {
                id: Date.now(),
                execution_time: newTask,
            };
            setNotSavedBot(prev => ({
                ...prev,
                tasks: [...prev.tasks, newTaskObj]
            }));
            setNewTask('');
            setShowTaskDropdown(false)
        }
    };

    const updateBot = (event) => {
        event.preventDefault();
        setWasValidated(true);
        if (!Object.values(isValidated).every(v => v.isValid)) return;
        props.setBot(notSavedBot);
        setSaveBotToggler(true);
        props.setShowSuccessToast(true)
    };

    const resetBot = (event) => {
        event.preventDefault();
        setNotSavedBot(savedBot);
    };

    const createBot = (event) => {
        event.preventDefault();
        setWasValidated(true);
        if (!Object.values(isValidated).every(v => v.isValid)) return;
        setSaveBotToggler(true);
        props.handleClose();
    }

    const listTrackedChannelsForm = notSavedBot.tracked_channels.map((channel, index) => (
        <span
            key={channel.id}
            className={`badge me-1 ${channel.invalid ? 'text-bg-danger' : 'text-bg-secondary'}`}
        >
            {channel.channel_unique_name}
            {channel.invalid && <span className="ms-1">(недоступен)</span>}
            <button type="button" className="btn-close btn-close-white ms-1" aria-label="Удалить" onClick={() => removeChannel(index)}></button>
        </span>
    ));

    const listTimestampsForm = notSavedBot.tasks.map((task, index) => (
        <span key={task.id} className="badge text-bg-secondary me-1">
            {task.execution_time}
            <button type="button" className="btn-close btn-close-white ms-1" aria-label="Удалить" onClick={() => removeTask(index)}></button>
        </span>
    ));

    const isFormValid = Object.values(isValidated).every(v => v.isValid);

    let buttons;
    let additionalBotFormFields;
    if (props.mode === 'update') {
        buttons = <>
            <button
                type="button"
                className="btn btn-success me-2"
                onClick={updateBot}
                disabled={!isFormValid}
            >
                Обновить
            </button>
            <button type="button" className="btn btn-danger" onClick={resetBot}>Сбросить</button>
        </>
    } else if (props.mode === 'create') {
        buttons = <>
            <button
                type="button"
                className="btn btn-success me-2"
                onClick={createBot}
                disabled={!isFormValid}
            >
                Создать
            </button>
        </>
        additionalBotFormFields = <>
            <div className="mb-3">
                <label className="form-label">Администрируемый канал</label>
                <input
                    type="text"
                    className={`form-control ${(wasValidated || touchedAdministratedChannel) &&
                            !isValidated.administratedChannelName.isValid ? 'is-invalid' : ''
                        }`}
                    value={notSavedBot.administrated_channel_name}
                    onChange={e => {
                        setNotSavedBot(prev => ({ ...prev, administrated_channel_name: e.target.value }));
                        if (wasValidated) {
                            setWasValidated(false);
                        }
                    }}
                    onBlur={() => setTouchedAdministratedChannel(true)} // Добавляем обработчик blur
                />
                {(wasValidated || touchedAdministratedChannel) &&
                    !isValidated.administratedChannelName.isValid && (
                        <div className="invalid-feedback">
                            {isValidated.administratedChannelName.msg}
                        </div>
                    )}
            </div>
        </>
    }

    return (
        <>
            <form className="px-3">
                <div className="mb-3 form-check">
                    <input type="checkbox" className="form-check-input" checked={notSavedBot.is_active} onChange={e => setNotSavedBot(prev => ({ ...prev, is_active: e.target.checked }))} />
                    <label className="form-check-label">Активен</label>
                </div>
                {additionalBotFormFields}
                <div className="mb-3">
                    <label className="form-label">Отслеживаемые каналы ({notSavedBot.tracked_channels.length} / {user.max_bot_channels})</label>
                    <div className="d-flex flex-wrap gap-1 mb-2">
                        {listTrackedChannelsForm}
                        <Dropdown
                            key={`new-channel-${notSavedBot.id}`}
                            show={showChannelDropdown}
                            onToggle={(isOpen) => {
                                setShowChannelDropdown(isOpen);
                                if (!isOpen) {
                                    setInvalidChannelName(false);
                                    setChannelAvailabilityError(false);
                                }
                            }}
                        >
                            <Dropdown.Toggle
                                size="sm"
                                id="dropdown-autoclose-inside"
                                disabled={user.max_bot_channels <= notSavedBot.tracked_channels.length}
                            >
                                + Добавить канал
                            </Dropdown.Toggle>
                            <Dropdown.Menu show={showChannelDropdown}>
                                <div className="p-2">
                                    <input
                                        type="text"
                                        className={`form-control mb-2 ${invalidChannelName || channelAvailabilityError ? 'is-invalid' : ''}`}
                                        value={newChannel}
                                        onChange={(e) => {
                                            setNewChannel(e.target.value);
                                            setInvalidChannelName(false);
                                            setChannelAvailabilityError(false);
                                        }}
                                        placeholder="Введите название канала"
                                    />
                                    {invalidChannelName && (
                                        <div className="invalid-feedback">
                                            Введено неверное имя канала
                                        </div>
                                    )}
                                    {channelAvailabilityError && (
                                        <div className="invalid-feedback">
                                            Канал недоступен или не существует
                                        </div>
                                    )}
                                    <button
                                        type="button"
                                        className="btn btn-success w-100"
                                        onClick={addChannel}
                                        disabled={checkingChannel}
                                    >
                                        {checkingChannel ? 'Проверка...' : 'Добавить'}
                                    </button>
                                </div>
                            </Dropdown.Menu>
                        </Dropdown>
                    </div>
                    {wasValidated && !isValidated.trackedChannels.isValid && (
                        <div className="text-danger">{isValidated.trackedChannels.msg}</div>
                    )}
                </div>
                <div className="mb-3">
                    <label className="form-label">Расписание написания постов ({notSavedBot.tasks.length} / {user.daily_posts_max_count})</label>
                    <div className="d-flex flex-wrap gap-1 mb-2">
                        {listTimestampsForm}
                        <Dropdown key={`new-task-${notSavedBot.id}`} show={showTaskDropdown} onToggle={(isOpen) => setShowTaskDropdown(isOpen)}>
                            <Dropdown.Toggle size="sm" id="dropdown-basic" disabled={user.daily_posts_max_count <= notSavedBot.tasks.length}>
                                + Добавить время
                            </Dropdown.Toggle>
                            <Dropdown.Menu show={showTaskDropdown}>
                                <input type="time" className="form-control mb-2" value={newTask} onChange={(e) => setNewTask(e.target.value)} />
                                <button type="button" className="btn btn-success w-100" onClick={addTask}>Добавить</button>
                            </Dropdown.Menu>
                        </Dropdown>
                    </div>
                    {wasValidated && !isValidated.tasks.isValid && (
                        <div className="text-danger">{isValidated.tasks.msg}</div>
                    )}
                </div>
                <div className="mb-3">
                    {buttons}
                </div>
            </form>
        </>
    )
}

export default BotForm;