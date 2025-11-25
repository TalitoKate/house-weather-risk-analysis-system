function initializeStreetView(lat, lng) {
    const panorama = new google.maps.StreetViewPanorama(
        document.getElementById('street-view'),
        {
            position: { lat: parseFloat(lat), lng: parseFloat(lng) },
            pov: {
                heading: 34,
                pitch: 10
            },
            zoom: 1
        }
    );
}
