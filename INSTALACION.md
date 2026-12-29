# Instalación del perfil

1. Crea un repositorio **público** llamado exactamente `CesarReyesBarrientos` desde https://github.com/new. Si ya existe, usa ese repositorio en lugar de crear otro.
2. Descomprime el ZIP. Los archivos deben quedar en la **raíz** del repositorio, incluyendo la carpeta oculta `.github`. No subas la carpeta contenedora.
3. En la página del repositorio, abre **Actions > Update animated GitHub activity > Run workflow** y selecciona la rama predeterminada. El primer gráfico mostrará un aviso mientras espera esta ejecución.
4. Tras una ejecución exitosa, el calendario y las estadísticas se actualizan automáticamente a diario. No necesitas crear tokens manuales ni contratar servicios externos.
5. Si el workflow no tiene permiso para escribir, revisa **Settings > Actions > General > Workflow permissions** y las reglas de protección de rama. Autoriza la escritura del bot solo si es compatible con tus reglas.
6. Abre https://github.com/CesarReyesBarrientos para comprobar cómo se muestra.

## Personalización

- `README.md`: contenido en inglés y español, tecnologías y enlaces.
- `assets/ultra-instinct.svg`: ilustración fan art con aura, texto y levitación animados. No necesita Actions.
- `assets/contributions.svg`: gráfico local, actualizado por el workflow.
- `scripts/generate_activity.py`: obtiene el calendario visible con la API GraphQL y genera el SVG sin paquetes externos.
- `.github/workflows/activity.yml`: automatización diaria y manual.

El calendario refleja la actividad que la API puede consultar con el token de GitHub Actions; no garantiza acceso a contribuciones privadas. La ejecución programada puede retrasarse y GitHub puede suspenderla en repositorios públicos inactivos. El primer gráfico no contiene cifras inventadas.

La mascota es una interpretación fan art no oficial de Goku Ultra Instinto, de Dragon Ball. Goku y Dragon Ball pertenecen a sus respectivos titulares.

Documentación: https://docs.github.com/es/account-and-profile/how-tos/profile-customization/managing-your-profile-readme
