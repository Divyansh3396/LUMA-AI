const { app, BrowserWindow, shell } = require("electron");
const path = require("node:path");

let mainWindow;
const DEV_SERVER_URL = process.env.VITE_DEV_SERVER_URL || "http://localhost:5173";

app.commandLine.appendSwitch(
    "autoplay-policy",
    "no-user-gesture-required"
);

function isAllowedDevUrl(rawUrl) {
    try {
        const url = new URL(rawUrl);
        return (
            url.protocol === "http:" &&
            ["localhost", "127.0.0.1"].includes(url.hostname) &&
            url.port === "5173"
        );
    } catch {
        return false;
    }
}

function createWindow() {
    mainWindow = new BrowserWindow({
        width: 1400,
        height: 900,
        minWidth: 1000,
        minHeight: 700,
        backgroundColor: "#05070a",
        show: false,
        title: "LUMA",
        autoHideMenuBar: true,
        webPreferences: {
            // Keep renderer isolated from Node.js APIs.
            contextIsolation: true,
            nodeIntegration: false,
            sandbox: true
        }
    });

    mainWindow.once("ready-to-show", () => {
        if (mainWindow && !mainWindow.isDestroyed()) {
            mainWindow.show();
        }
    });

    // Keep navigation inside the local Vite app in development.
    mainWindow.webContents.on("will-navigate", (event, navigationUrl) => {
        if (!isAllowedDevUrl(navigationUrl)) {
            event.preventDefault();
        }
    });

    // Open external links in the user's default browser, not inside LUMA.
    mainWindow.webContents.setWindowOpenHandler(({ url }) => {
        if (url.startsWith("https://") || url.startsWith("http://")) {
            shell.openExternal(url).catch((error) => {
                console.error("Could not open external URL:", error);
            });
        }
        return { action: "deny" };
    });

    mainWindow.on("closed", () => {
        mainWindow = null;
    });

    if (app.isPackaged) {
        // Production build: load Vite's generated renderer files.
        mainWindow.loadFile(path.join(__dirname, "dist", "index.html"));
    } else {
        mainWindow.loadURL(DEV_SERVER_URL);
    }
}

const hasSingleInstanceLock = app.requestSingleInstanceLock();

if (!hasSingleInstanceLock) {
    app.quit();
} else {
    app.on("second-instance", () => {
        if (mainWindow) {
            if (mainWindow.isMinimized()) mainWindow.restore();
            mainWindow.focus();
        }
    });

    app.whenReady().then(() => {
        createWindow();

        app.on("activate", () => {
            if (BrowserWindow.getAllWindows().length === 0) {
                createWindow();
            }
        });
    });

    app.on("window-all-closed", () => {
        if (process.platform !== "darwin") {
            app.quit();
        }
    });
}
