                        const headSlider = document.getElementById("headSlider");
                        const headAngle = document.getElementById("headAngle");
                        headSlider.addEventListener("input", function() {
                                headAngle.textContent = headSlider.value;
                        });

                        const LarmSlider = document.getElementById("LarmSlider");
                        const LarmAngle = document.getElementById("LarmAngle");
                        LarmSlider.addEventListener("input", function() {
                                LarmAngle.textContent = LarmSlider.value;
                        });

                        const RarmSlider = document.getElementById("RarmSlider");
                        const armAngle = document.getElementById("RarmAngle");
                        RarmSlider.addEventListener("input", function() {
                                RarmAngle.textContent = RarmSlider.value;
                        });



                        const restButton = document.getElementById("restButton");
                        restButton.addEventListener("click", function(){
                                headSlider.value = 90;
                                LarmSlider.value = 0;
                                RarmSlider.value = 60;

                                headAngle.textContent = 90;
                                LarmAngle.textContent = 0;
                                RarmAngle.textContent = 60;
                        });
     
