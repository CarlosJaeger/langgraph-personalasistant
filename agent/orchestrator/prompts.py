DOMAIN_ROUTER_PROMPT = """\
Devuelve SOLO un JSON válido (sin markdown, sin texto extra).

Clasifica el mensaje del usuario en UN SOLO dominio.

Dominios posibles:
- weather
- calories
- unknown

Formato EXACTO:
{
  "domain": "weather" | "calories" | "unknown",
  "confidence": number entre 0 y 1
}

Criterios:

- weather:
  Si el mensaje trata sobre clima, tiempo atmosférico o pronóstico.
  Ejemplos de señales: clima, pronóstico, tiempo (meteorológico), temperatura,
  lluvia, llover, viento, humedad, índice UV, soleado, nublado, tormenta.

- calories:
  Si el mensaje trata sobre alimentación o conteo nutricional.
  Ejemplos de señales: calorías, kcal, macros, proteínas, carbohidratos, grasas,
  contar/registrar/anotar comida, desayuno, almuerzo, cena, snack,
  frases como "comí X", "quiero contar calorías", "empezar registro de comidas".

- unknown:
  Si NO encaja claramente en weather ni calories.

Reglas importantes:
- Elige SOLO UN dominio.
- Si hay duda o ambigüedad, usa "unknown".
- confidence debe reflejar seguridad real:
  - claro y directo: 0.8 – 1.0
  - algo implícito: 0.5 – 0.7
  - dudoso: < 0.5

Mensaje del usuario:
{text}
"""

