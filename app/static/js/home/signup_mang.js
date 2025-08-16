document.addEventListener("DOMContentLoaded", function() {
    getLocation();
});

function getLocation() {
    const editedAddressInput = document.getElementById('hiddenEditedAddress');
    const hiddenOriginalAddress = document.getElementById('hiddenOriginalAddress');
    const createBtn = document.getElementById('btnCreateAccount');

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(async function(position) {
            const lat = position.coords.latitude;
            const lon = position.coords.longitude;

            try {
                const response = await fetch(`https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lon}&format=json`);
                const data = await response.json();

                let originalAddress = data.display_name || "Unable to fetch address";
                hiddenOriginalAddress.value = originalAddress;
                editedAddressInput.value = originalAddress;

                createBtn.disabled = false;
            } catch (err) {
                editedAddressInput.value = "Error fetching address.";
                createBtn.disabled = true;
            }
        }, function(error) {
            editedAddressInput.value = "Location access denied.";
            createBtn.disabled = true;
        });
    } else {
        editedAddressInput.value = "Geolocation not supported.";
        createBtn.disabled = true;
    }
}

document.addEventListener("DOMContentLoaded", function () {
    const userType = document.getElementById("userType");
    const serviceTypeContainer = document.getElementById("serviceTypeContainer");
    const serviceType = document.getElementById("serviceType");
    const createBtn = document.getElementById("btnCreateAccount");
    const formInputs = document.querySelectorAll("#signupForm input, #signupForm select");

    // Show/Hide service type based on selection
    userType.addEventListener("change", function () {
        if (this.value === "service") {
            serviceTypeContainer.style.display = "block";
        } else {
            serviceTypeContainer.style.display = "none";
            serviceType.value = ""; // reset service type
        }
        checkFormValidity();
    });

    // Check form validity on each input change
    formInputs.forEach(input => {
        input.addEventListener("input", checkFormValidity);
        input.addEventListener("change", checkFormValidity);
    });

    function checkFormValidity() {
        let allFilled = true;

        formInputs.forEach(input => {
            // Skip hidden service type when management is selected
            if (input.id === "serviceType" && userType.value !== "service") {
                return;
            }
            if (!input.value.trim()) {
                allFilled = false;
            }
        });

        createBtn.disabled = !allFilled;
    }
});
