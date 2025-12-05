import React, { useState } from "react";


function Header(props) {
    return (
        <>
        <nav className="navbar navbar-expand bg-dark border-bottom border-body mb-4" data-bs-theme="dark">
            <div className="container">
                {props.children}
            </div>
        </nav>
        </>
    );
}

export default Header;