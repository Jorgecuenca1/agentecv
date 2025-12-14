import json
from django.conf import settings
from openai import OpenAI


class CVAnalyzerService:
    """Servicio para analizar hojas de vida usando OpenAI"""

    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def analyze_resume(self, agent, resume, use_rag=False, context_resumes=None):
        """
        Analiza una hoja de vida usando el agente configurado
        """
        system_prompt = agent.get_system_prompt()

        if use_rag and context_resumes:
            context = self._build_rag_context(context_resumes)
            system_prompt += f"\n\nCONTEXTO DE OTROS CANDIDATOS PARA COMPARACION:\n{context}"

        user_message = f"""
        Analiza la siguiente hoja de vida y proporciona tu evaluacion:

        {resume.get_full_text()}

        Responde en formato JSON con la siguiente estructura:
        {{
            "puntuacion": <numero del 0 al 100>,
            "puntuacion_experiencia": <numero del 0 al 100>,
            "puntuacion_educacion": <numero del 0 al 100>,
            "puntuacion_habilidades": <numero del 0 al 100>,
            "puntuacion_otros": <numero del 0 al 100>,
            "fortalezas": "<lista de fortalezas del candidato>",
            "debilidades": "<lista de debilidades o areas de mejora>",
            "recomendacion": "<recomendado|con_reservas|no_recomendado>",
            "justificacion": "<justificacion detallada de la evaluacion>"
        }}
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)
            return {
                'success': True,
                'data': result
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _build_rag_context(self, resumes):
        """Construye contexto de otros CVs para RAG"""
        context_parts = []
        for i, resume in enumerate(resumes[:5], 1):
            context_parts.append(f"""
            --- CANDIDATO {i} ---
            Nombre: {resume.nombre_completo}
            Titulo: {resume.titulo_profesional}
            Experiencia: {resume.anos_experiencia} anos
            Habilidades: {resume.habilidades[:200]}...
            """)
        return "\n".join(context_parts)

    def compare_candidates(self, agent, resumes):
        """Compara multiples candidatos y genera un ranking"""
        system_prompt = f"""
        Eres un experto en recursos humanos. Tu tarea es comparar candidatos
        para el puesto de: {agent.puesto_vacante}

        {agent.criterios_evaluacion}

        Debes generar un ranking de los candidatos evaluados.
        """

        candidates_info = "\n\n".join([
            f"CANDIDATO {i+1}:\n{r.get_full_text()[:1000]}"
            for i, r in enumerate(resumes)
        ])

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"""
                    Compara los siguientes candidatos y genera un ranking:

                    {candidates_info}

                    Responde en formato JSON con:
                    {{
                        "ranking": [
                            {{"nombre": "...", "posicion": 1, "motivo": "..."}},
                            ...
                        ],
                        "resumen_comparativo": "..."
                    }}
                    """}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            return {
                'success': True,
                'data': json.loads(response.choices[0].message.content)
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
