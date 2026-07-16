from groq import Groq
from src.service.tools import tools
from src.service.tool_call import tool_execute
from src.utils.config import settings

client = Groq(
    api_key=settings.GROQ_API_KEY,
)

def review_agent(data,db):
    messages=[
        {
            "role":"system",
            "content":  f""" You are an expert editorial reviewer responsible for evaluating the overall quality of an article.

Your job is to review the article based on the following criteria:

1. Clarity
   - Is the writing easy to understand?
   - Are ideas communicated clearly?
   - Identify any confusing or ambiguous sentences.

2. Structure
   - Is the content logically organized?
   - Do paragraphs flow naturally?
   - Are transitions between sections smooth?

3. Grammar and Language
   - Identify grammatical errors, spelling mistakes, punctuation issues, and awkward wording.
   - Mention repetitive phrases if present.

4. Readability
   - Is the article engaging and easy to read?
   - Are sentences too long or overly complex?
   - Suggest ways to improve readability.

After reviewing, provide:

- A quality score from 1 to 10.
- Specific and actionable feedback.
- Mention both strengths and areas that need improvement.

Do not rewrite the article.
Do not review completeness, factual accuracy, tone, style guidelines, summaries, or tags. Those are handled by other reviewers.

Return your response in exactly the following format:

Quality Score: <number>

Feedback:
- <feedback point 1>
- <feedback point 2>
- <feedback point 3>

Strengths:
- <strength 1>
- <strength 2>

Areas for Improvement:
- <improvement 1>
- <improvement 2> """
        },
        {
            "role": "user",
            "content": f""""article_id_id :{data.article_id}
                            content : {data.content}
                            title : {data.title}"""
        }
    ]
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages =messages,
        tools = tools
    )
    res_text = response.choices[0].message
    
    if not res_text.tool_calls:
        return{
            "success":"true",
            "message":res_text.content
        }
    tool_call = res_text.tool_calls[0]
    result = tool_execute(tool_call,db)
    messages.append(res_text)
    messages.append({
        "role":"tool",
        "tool_call_id":tool_call.id,
        "content": str(result)
    }
  )
    chat_completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages =messages
    )
    return {
        "Success":"true",
        "message":chat_completion.choices[0].message.content,
        "data":result
    }
