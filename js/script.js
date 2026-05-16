console.log("Portafolio de Sistemas Operativos cargado correctamente");

// Animación simple al hacer scroll
const actividades = document.querySelectorAll('.actividad');

window.addEventListener('scroll', () => {

    actividades.forEach((actividad) => {

        const posicion = actividad.getBoundingClientRect().top;
        const tamañoPantalla = window.innerHeight / 1.2;

        if(posicion < tamañoPantalla){
            actividad.style.opacity = '1';
            actividad.style.transform = 'translateY(0px)';
        }
    });
});

// Estado inicial
actividades.forEach((actividad) => {
    actividad.style.opacity = '0';
    actividad.style.transform = 'translateY(30px)';
    actividad.style.transition = 'all 0.6s ease';
});