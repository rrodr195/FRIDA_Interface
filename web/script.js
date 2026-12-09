const API_BASE_URL = `http://${window.location.hostname}:5000`;


// Connection Status
function updateConnectionStatus() {

	const statusIndicator = document.getElementById("statusIndicator");
	const statusText = document.getElementById("statusText");

	fetch(`${API_BASE_URL}/api/status`)
	.then(response => {
		if (!response.ok) {
			throw new Error("Backend unavailable");
		}

		return response.json();
	})
	.then(data => {

		if (data.mode === "simulation") {

			statusIndicator.className = "status-dot simulation";
			statusText.textContent = "Simulation";
		}
		else if (data.mode === "physical" && data.hardware === "connected") {

			statusIndicator.className = "status-dot connected";
			statusText.textContent = "Connected";
		}
	})
	.catch(error => {

		statusIndicator.className = "status-dot offline";
		statusText.textContent = "Offline";
	});
}

updateConnectionStatus();

setInterval(updateConnectionStatus, 5000);


// HTML Elements

const headSlider = document.getElementById("headSlider");
const headAngle = document.getElementById("headAngle");

const LarmSlider = document.getElementById("LarmSlider");
const LarmAngle = document.getElementById("LarmAngle");

const RarmSlider = document.getElementById("RarmSlider");
const RarmAngle = document.getElementById("RarmAngle");

const clawSlider = document.getElementById("clawSlider");
const clawAngle = document.getElementById("clawAngle");

const restButton = document.getElementById("restButton");

const waveButton = document.getElementById("waveButton");
const pointButton = document.getElementById("pointButton");
const movementStatus = document.getElementById("movementStatus");




 // Single Control At A Time

let controlInUse = false;
let manualInteractionActive = false;
let pendingServoCommands = 0;

let movementStatusTimer = null;

function setControlsDisabled(disabled, activeSlider = null) {

        headSlider.disabled = disabled && headSlider !== activeSlider;
        LarmSlider.disabled = disabled && LarmSlider !== activeSlider;
        RarmSlider.disabled = disabled && RarmSlider !== activeSlider;
        clawSlider.disabled = disabled && clawSlider !== activeSlider;

        restButton.disabled = disabled;
        waveButton.disabled = disabled;
        pointButton.disabled = disabled;
}


function lockControls(activeSlider = null) {

        controlInUse = true;
        setControlsDisabled(true, activeSlider);
}


function unlockControls() {

        controlInUse = false;
        setControlsDisabled(false);
}


function beginManualInteraction(slider) {

        if (controlInUse) {
                return false;
        }

        manualInteractionActive = true;
        lockControls(slider);

        return true;
}


function endManualInteraction() {

        manualInteractionActive = false;

        if (pendingServoCommands === 0) {
                unlockControls();
        }
}



// Servo Commands

let servoCommandQueue = Promise.resolve();

function sendServoCommand(servoName, angle) {

	pendingServoCommands++;

	const command = servoCommandQueue.then(() => {

		return fetch(`${API_BASE_URL}/api/servo/${servoName}`,{
			method: "POST",
			headers: {"Content-Type": "application/json"},
			body: JSON.stringify({ angle: Number(angle)})
		})

		.then(response => {
			if (!response.ok) {
				throw new Error("Servo command failed");
			}

			return response.json();
		});
	});

	servoCommandQueue = command.catch(() => {});

	return command

	.then(data => console.log(data))
	.catch(error => {
		console.error("Servo Error:", error);
	})
	.finally(() => {

		pendingServoCommands--;

		if (pendingServoCommands === 0 && !manualInteractionActive) {
			unlockControls();
		}
	});
}


// Slider Setup

function setupSlider(slider, angleDisplay, servoName) {

	slider.addEventListener("pointerdown", function() {
		beginManualInteraction(slider);
	});

	slider.addEventListener("pointerup", function() {
		endManualInteraction();
	});
	slider.addEventListener("pointercancel", function () {
		endManualInteraction();
	});

	slider.addEventListener("input", function() {

		if (!manualInteractionActive) {
			return;
		}

		angleDisplay.textContent = slider.value;

		sendServoCommand(servoName, slider.value);
	});
}

setupSlider(headSlider, headAngle, "head");
setupSlider(LarmSlider, LarmAngle, "left_arm");
setupSlider(RarmSlider, RarmAngle, "right_arm");
setupSlider(clawSlider, clawAngle, "claw");



// Return to Rest

restButton.addEventListener("click", function(){

	if (controlInUse) {
		return;
	}

	lockControls();

	fetch(`${API_BASE_URL}/api/rest`,{
		method: "POST"
	})
	.then(response => {
		if (!response.ok) {
			throw new Error("Return to rest failed");
		}

		return response.json();
	})
	.then(data => {

		headSlider.value = 150;
		LarmSlider.value = 0;
		RarmSlider.value = 60;
		clawSlider.value = 0;


		headAngle.textContent = 150;
		LarmAngle.textContent = 0;
		RarmAngle.textContent = 60;
		clawAngle.textContent = 0;

		console.log(data.message);
	})
	.catch(error => {
		console.error("Return to rest error:", error);
		alert("Unable to return FRIDA to rest. Please try again.");
	})
	.finally(() => {
		unlockControls();
	});
});




// Movement Presets

function runMovement(movementName) {

	if (controlInUse) {
		return;
	}

	clearTimeout(movementStatusTimer);

	lockControls();

        movementStatus.textContent = `Running ${movementName}...`;
        movementStatus.className = "running";

        fetch(`${API_BASE_URL}/api/movement/${movementName}`, {
                method: "POST"
        })
        .then(response => {
                if (!response.ok) {
			const error = new Error("Movement failed");
			error.status = response.status;
                        throw error;
                }

                return response.json();
        })
        .then(data => {

                movementStatus.textContent = `${movementName} completed successfully!`;
		movementStatus.className = "success";

		movementStatusTimer = setTimeout(() => {
			movementStatus.textContent = "Ready for movement";
			movementStatus.className = "ready";
		}, 5000);
        })
        .catch(error => {

		if (error instanceof TypeError) {
			movementStatus.textContent = "Backend connection lost.";
		}
		else if (error.status === 404) {
			movementStatus.textContent = "Movement not recognized.";
		}
		else {
			movementStatus.textContent = "Unable to complete movement. Please try again.";
		}

		movementStatus.className = "error";
                console.error("Movement error:", error);

		movementStatusTimer = setTimeout(() => {
			movementStatus.textContent = "Ready for movement";
                        movementStatus.className = "ready";
		}, 5000);
        })
        .finally(() => {
                unlockControls();
        });
}


waveButton.addEventListener("click", function() {
        runMovement("wave");
});


pointButton.addEventListener("click", function() {
        runMovement("point");
});
