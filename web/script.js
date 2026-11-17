const API_BASE_URL = "http://127.0.0.1:5000";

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


function sendServoCommand(servoName, angle) {
	fetch(`${API_BASE_URL}/api/servo/${servoName}`,{
		method: "POST",
		headers: {"Content-Type": "application/json"},
		body: JSON.stringify({ angle: Number(angle)})

	})
	.then(response => response.json())
	.then(data => console.log(data))
	.catch(error => console.error("Error:", error));
}




const headSlider = document.getElementById("headSlider");
const headAngle = document.getElementById("headAngle");


headSlider.addEventListener("input", function() {
	headAngle.textContent = headSlider.value;
	sendServoCommand("head", headSlider.value);
});


const LarmSlider = document.getElementById("LarmSlider");
const LarmAngle = document.getElementById("LarmAngle");

LarmSlider.addEventListener("input", function() {
	LarmAngle.textContent = LarmSlider.value;
	sendServoCommand("left_arm", LarmSlider.value);
});


const RarmSlider = document.getElementById("RarmSlider");
const RarmAngle = document.getElementById("RarmAngle");

RarmSlider.addEventListener("input", function() {
	RarmAngle.textContent = RarmSlider.value;
	sendServoCommand("right_arm", RarmSlider.value);
});


const clawSlider = document.getElementById("clawSlider");
const clawAngle = document.getElementById("clawAngle");

clawSlider.addEventListener("input", function() {
	clawAngle.textContent = clawSlider.value;
	sendServoCommand("claw", clawSlider.value);

});


const restButton = document.getElementById("restButton");

restButton.addEventListener("click", function(){
	headSlider.value = 150;
	LarmSlider.value = 0;
	RarmSlider.value = 60;
	clawSlider.value = 0;


	headAngle.textContent = 150;
	LarmAngle.textContent = 0;
	RarmAngle.textContent = 60;
	clawAngle.textContent = 0;

	sendServoCommand("head", 150);
	sendServoCommand("left_arm", 0);
	sendServoCommand("right_arm", 60);
	sendServoCommand("claw", 0);
});

