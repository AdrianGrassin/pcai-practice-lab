"""Local retrieval and optional Unsloth Studio request. Use only synthetic text."""
import getpass, time, requests, chromadb
from sklearn.feature_extraction.text import TfidfVectorizer
docs = [
 'GPU capacity: if a pod is Pending, inspect scheduling events and GPU quota.',
 'Access: if a bucket returns AccessDenied, check the identity and permission to read that object.',
 'Support: escalate open tickets after 24 hours to the duty engineer.',
 'GPU training: a CUDA out of memory error can require a smaller batch size.']
ids=['capacity','access','support','training']
db=chromadb.EphemeralClient()

def retrieve(question, semantic=False):
    col=db.get_or_create_collection('semantic' if semantic else 'lexical')
    if semantic:  # Chroma default embedding model downloads on first use
        col.upsert(ids=ids,documents=docs)
        args=dict(query_texts=[question])
    else:
        enc=TfidfVectorizer()
        data=enc.fit_transform(docs).toarray()
        col.upsert(ids=ids,documents=docs,embeddings=data.tolist())
        query=enc.transform([question]).toarray()
        if not query.any(): return []
        args=dict(query_embeddings=query.tolist())
    result=col.query(**args,n_results=2)
    return list(zip(result['ids'][0], result['documents'][0]))

def ask(question, hits):
    port=int(input('Local Unsloth port (see app): '))
    url=f'http://127.0.0.1:{port}/v1'
    headers={'Authorization':'Bearer '+getpass.getpass('Local Unsloth API key: ')}
    r=requests.get(url+'/models',headers=headers,timeout=10)
    r.raise_for_status()
    print([x['id'] for x in r.json()['data']])
    model=input('ID of loaded chat model: ').strip()
    context='\n'.join(f'[{key}] {doc}' for key,doc in hits)
    messages=[dict(role='system',content='Use only the supplied notes. Cite the note ID. If unsupported say Unknown.'),
              dict(role='user',content=f'Notes:\n{context}\nQuestion: {question}')]
    start=time.monotonic()
    r=requests.post(url+'/chat/completions',headers=headers,json=dict(model=model,messages=messages,max_tokens=512,stream=False),timeout=180)
    r.raise_for_status()
    print(r.json()['choices'][0]['message']['content'],round(time.monotonic()-start,2),'seconds')

if __name__=='__main__':
    q=input('Question [Why is my GPU pod Pending?] ').strip() or 'Why is my GPU pod Pending?'
    hits=retrieve(q,input('Download/use semantic embeddings? [y/N] ').lower()=='y')
    print(hits)
    if input('Send these notes to local Unsloth? [y/N] ').lower()=='y': ask(q,hits)
