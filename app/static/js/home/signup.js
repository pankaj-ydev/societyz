let originalAddress = "";

// Toggle Verify Button for Room No.
function toggleVerifyButton(input) {
    const verifyBtn = document.getElementById('btnVerifyRoom');
    const verifiedIcon = document.getElementById('iconVerified');
    const invalidIcon = document.getElementById('iconInvalid');
    const createBtn = document.getElementById('btnCreateAccount');

    verifiedIcon.classList.add('d-none');
    invalidIcon.classList.add('d-none');
    createBtn.disabled = true;

    if (input.value.trim() !== "") {
        verifyBtn.classList.remove('d-none');
    } else {
        verifyBtn.classList.add('d-none');
    }
}

// Verify Room No.
function verifyRoomNumber() {
    const roomInput = document.getElementById('inputRoomNo').value.trim();
    const verifyBtn = document.getElementById('btnVerifyRoom');
    const verifiedIcon = document.getElementById('iconVerified');
    const invalidIcon = document.getElementById('iconInvalid');
    const createBtn = document.getElementById('btnCreateAccount');

    const normalized = roomInput.replace(/\s+/g, '').toUpperCase();
    const match = normalized.match(/^([ABC])-(\d{1,3})$/);

    if (match) {
        verifyBtn.classList.add('d-none');
        verifiedIcon.classList.remove('d-none');
        invalidIcon.classList.add('d-none');
        createBtn.disabled = false;
    } else {
        verifyBtn.classList.remove('d-none');
        verifiedIcon.classList.add('d-none');
        invalidIcon.classList.remove('d-none');
        createBtn.disabled = true;
    }
}

// Handle Resident Type Change
function handleResidentChange(select) {
    const type = select.value;
    const residentFields = document.getElementById('sectionResidentFields');
    const outsideFields = document.getElementById('sectionOutsideFields');
    const referralInput = document.getElementById('inputReferral');
    const createBtn = document.getElementById('btnCreateAccount');

    if (type === "society_member") {
        residentFields.classList.remove('d-none');
        outsideFields.classList.add('d-none');
        referralInput.required = false;
        createBtn.disabled = true;
    } 
    else if (type === "non_society_member") {
        residentFields.classList.add('d-none');
        outsideFields.classList.remove('d-none');
        referralInput.required = true;
        createBtn.disabled = true;
        getLocation();
    } 
    else {
        residentFields.classList.add('d-none');
        outsideFields.classList.add('d-none');
        referralInput.required = false;
        createBtn.disabled = true;
    }
}

// Get User Location and Fill Both Addresses
function getLocation() {
    const editedAddressInput = document.getElementById('hiddenEditedAddress'); // visible edited field
    const hiddenOriginalAddress = document.getElementById('hiddenOriginalAddress'); // hidden field
    const createBtn = document.getElementById('btnCreateAccount');

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(async function(position) {
            const lat = position.coords.latitude;
            const lon = position.coords.longitude;

            try {
                const response = await fetch(`https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lon}&format=json`);
                const data = await response.json();
                
                originalAddress = data.display_name || "Unable to fetch address";

                // Fill hidden + visible fields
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
