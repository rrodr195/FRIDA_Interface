                      


function sendServoCommand(servoName, angle) {
	fetch(`http://127.0.0.1:5000/api/servo/${servoName}`,{
		method: "POST",
		headers: {"Content-Type": "application/json"},
		body: JSON.stringify({ angle: Number(angle)})

	})
	.then(response => respone.json())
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

                        
const restButton = document.getElementById("restButton");

restButton.addEventListener("click", function(){
	headSlider.value = 150;
	LarmSlider.value = 0;
	RarmSlider.value = 60;


	headAngle.textContent = 150;     
	LarmAngle.textContent = 0;
	RarmAngle.textContent = 60;        

	sendServoCommand("head", 150);
	sendServoCommand("left_arm", 0);
	sendServoCommand("right_arm", 60);
});
     
