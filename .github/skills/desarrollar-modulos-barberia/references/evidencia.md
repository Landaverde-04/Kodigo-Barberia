# Cómo demostrar el efecto de la skill

## Invocación

Si la herramienta reconoce esta carpeta, selecciona `desarrollar-modulos-barberia` mediante su mecanismo de skills. Si no aparece, pide explícitamente:

```text
Lee y aplica .github/skills/desarrollar-modulos-barberia/SKILL.md.
Estoy trabajando como [integrante]. Mi tarea es [función concreta].
Identifica el módulo y las interfaces existentes antes de editar y verifica
el comportamiento con pruebas pertinentes. Respeta el alcance autorizado.
```

Sustituye los campos por una tarea real. La lectura explícita permite seguir las instrucciones aunque el cliente no descubra automáticamente `.github/skills/`; no demuestra activación automática. Registrar cómo se cargó realmente la skill. No asumir que todos los clientes buscan skills en la misma carpeta.

## Evidencia de una ejecución real

Guarda el registro en `docs/evidencias/` cuando se haya usado en una tarea autorizada. Incluye:

- Fecha, herramienta y versión/commit del proyecto cuando estén disponibles.
- Solicitud original y mecanismo de carga: selección automática, selección explícita o lectura por ruta.
- Skill aplicada y documentos/código consultados.
- Decisiones concretas que influyó: función reutilizada, propiedad conservada, contrato respetado o incertidumbre consultada.
- Archivos modificados y referencia al diff o commit si existe.
- Comandos ejecutados y resultados reales; separa pendientes y comprobación visual.
- Capturas o extractos sin contraseñas, tokens, datos personales ni `.env`.

La existencia de SKILL.md y su validación de formato no prueban integración conductual. Los ejemplos de esta carpeta no se deben copiar como resultados, ni atribuir retroactivamente a la skill el desarrollo anterior. Para comparar con un caso sin skill, ejecútalo realmente en un entorno aislado y registra ambas salidas; no inventes una comparación.
