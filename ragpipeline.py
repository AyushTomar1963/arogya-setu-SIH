# # import os
# # import openai
# # import pickle
# # from google.cloud import aiplatform
# # from langchain_google_vertexai import ChatVertexAI
# # from langchain.prompts import PromptTemplate
# # from langchain.schema.runnable import RunnablePassthrough
# # from langchain.schema import StrOutputParser
# # from vertexai.preview.language_models import TextEmbeddingModel
# # from langchain_openai import ChatOpenAI
# # openai.api_key = os.environ.get("OPENAI_API_KEY")
# # PROJECT_ID = "project-api-465507"  # Your GCP project ID
# # REGION = "asia-south1"
# # os.environ["GOOGLE_CLOUD_PROJECT"] = "project-api-465507"
# # os.environ["PROJECT_ID"] = "project-api-465507"
# # INDEX_ENDPOINT_ID = "projects/154508458210/locations/asia-south1/indexEndpoints/1506682773774008320" # Full endpoint resource name
# # DEPLOYED_INDEX_ID = "124394347520065536" # Deployed Index ID (numeric only)
# # print("Loading TF-IDF vectorizer...")
# # with open('tfidf_vectorizer.pkl', 'rb') as f:
# #     vectorizer = pickle.load(f)
# # # --- Initialize embedding model ---
# # embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004"
# #     )
# # print("GOOGLE_CLOUD_PROJECT:", os.environ.get("GOOGLE_CLOUD_PROJECT"))
# # print("PROJECT_ID:", os.environ.get("PROJECT_ID"))

# # # Initialize Vertex AI
# # aiplatform.init(project=PROJECT_ID, location=REGION)

# # print("RAG Pipeline Configuration Loaded.")

# # # --- 2. HELPER FUNCTIONS ---
# # def get_dense_embedding(text: str):
# #     """Generate dense embeddings using Vertex AI"""
# #     return embedding_model.get_embeddings([text])[0].values    

# # def get_sparse_embedding(text: str):
# #     """Generate sparse embeddings using TF-IDF"""
# #     tfidf_vector = vectorizer.transform([text])
# #     return {
# #         "values": [float(val) for val in tfidf_vector.data],
# #         "dimensions": [int(dim) for dim in tfidf_vector.indices]
# #     }
# # # --- 3. RETRIEVER FUNCTION ---
# # def retrieve_context(query_text: str):
# #     """Query the deployed Vertex AI index and retrieve relevant context"""
# #     from google.cloud.aiplatform.matching_engine.matching_engine_index_endpoint import HybridQuery

# #     print(f"Retrieving context for query: '{query_text}'")
# #     try:
# #         # Get the endpoint reference
# #         my_index_endpoint = aiplatform.MatchingEngineIndexEndpoint(index_endpoint_name=INDEX_ENDPOINT_ID)

# #         # Create dense and sparse embeddings for the query
# #         query_dense_emb = get_dense_embedding(query_text)
# #         query_sparse_emb = get_sparse_embedding(query_text)

# #         # Build the Hybrid Query object
# #         hybrid_query = HybridQuery(
# #             dense_embedding=query_dense_emb,
# #             sparse_embedding_dimensions=query_sparse_emb["dimensions"],
# #             sparse_embedding_values=query_sparse_emb["values"],
# #             rrf_ranking_alpha=0.5  # 50/50 balance between dense and sparse
# #         )

# #         # Find the nearest neighbors
# #         response = my_index_endpoint.find_neighbors(
# #             deployed_index_id="deployed_hybrid_index_09292340",
# #             queries=[hybrid_query],
# #             num_neighbors=3  # Get the top 3 most relevant chunks
# #         )

# #         # Format the results into a single string: EXTRACT ACTUAL TEXT!
# #         context_str = ""
# #         for match in response[0]:
# #             print("\nDUMP:", match)
# #             print(dir(match))
# #             # The key below ("text") must match how you stored text in your index metadata.
# #             doc_text = ""
# #             try:
# #                 doc_text = match.metadata.get("text")  # Or change "text" to whatever key you used!
# #             except Exception as e:
# #                 print(f"Metadata extraction error: {e}")
# #             if doc_text:
# #                 context_str += doc_text + "\n"
# #             else:
# #                 context_str += f"[Source: {match.id}] (No text in metadata)\n"
# #         return context_str
# #     except Exception as e:
# #         print(f"Error in retrieve_context: {e}")
# #         return ""

# # # --- 4. LLM AND PROMPT SETUP ---
# # llm = ChatOpenAI(model="gpt-4", temperature=0.2)

# # template = """
# # You are a helpful and respectful public health assistant named Arogya Sahayak.
# # You provide accurate health information based on official government guidelines and medical sources.
# # Always prioritize safety and recommend consulting healthcare professionals for serious concerns.

# # CONTEXT:
# # {context}

# # QUESTION:
# # {question}

# # ANSWER:
# # """

# # prompt = PromptTemplate(template=template, input_variables=["context", "question"])

# # # --- 5. RAG RESPONSE FUNCTION ---
# # def get_rag_response(query: str) -> str:
# #     """
# #     Main function to get RAG response for a query
# #     """
# #     try:
# #         # Retrieve relevant context
# #         retrieved_context = retrieve_context(query)
# #         if not retrieved_context:
# #             return "I am sorry, but I could not find any relevant information in my official sources for your query."
# #         # Create and run the LLM chain
# #         llm_chain = prompt | llm | StrOutputParser()
# #         response = llm_chain.invoke({
# #             "context": retrieved_context,
# #             "question": query
# #         })
# #         return response
# #     except Exception as e:
# #         print(f"Error during RAG chain execution: {e}")
# #         return "I am sorry, I am having trouble processing your request right now."

# # # --- 6. TEST FUNCTION (Optional) ---
# # def test_rag_pipeline():
# #     """Test function to verify the RAG pipeline works"""
# #     test_query = "What are the symptoms of dengue fever?"
# #     print(f"Testing with query: {test_query}")
# #     response = get_rag_response(test_query)
# #     print(f"Response: {response}")

# # if __name__ == "__main__":
# #     # Test the pipeline
# #     test_rag_pipeline()    
# import os
# import json
# import openai
# import pickle
# from google.cloud import aiplatform
# from vertexai.preview.language_models import TextEmbeddingModel
# from translator import TranslationService

# # Set environment & config
# openai.api_key = os.environ.get("OPENAI_API_KEY")
# PROJECT_ID = "project-api-465507"
# REGION = "asia-south1"
# INDEX_ENDPOINT_ID = "projects/154508458210/locations/asia-south1/indexEndpoints/1506682773774008320"
# DEPLOYED_INDEX_ID = "deployed_hybrid_index_09292340"

# os.environ["GOOGLE_CLOUD_PROJECT"] = PROJECT_ID
# translator = TranslationService()

# # Load vectorizer and chunk text mapping
# print("Loading TF-IDF vectorizer...")
# with open('tfidf_vectorizer.pkl', 'rb') as f:
#     vectorizer = pickle.load(f)

# with open("rag_sources/id_to_text.json", "r", encoding="utf-8") as f:
#     id_to_text = json.load(f)

# embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
# aiplatform.init(project=PROJECT_ID, location=REGION)
# print("RAG Pipeline Configuration Loaded.")

# def get_dense_embedding(text: str):
#     return embedding_model.get_embeddings([text])[0].values

# def get_sparse_embedding(text: str):
#     tfidf_vector = vectorizer.transform([text])
#     return {
#         "values": [float(val) for val in tfidf_vector.data],
#         "dimensions": [int(dim) for dim in tfidf_vector.indices]
#     }

# def retrieve_context(query_text: str):
#     from google.cloud.aiplatform.matching_engine.matching_engine_index_endpoint import HybridQuery

#     print(f"Retrieving context for query: '{query_text}'")
#     try:
#         my_index_endpoint = aiplatform.MatchingEngineIndexEndpoint(index_endpoint_name=INDEX_ENDPOINT_ID)
#         query_dense_emb = get_dense_embedding(query_text)
#         query_sparse_emb = get_sparse_embedding(query_text)
#         hybrid_query = HybridQuery(
#             dense_embedding=query_dense_emb,
#             sparse_embedding_dimensions=query_sparse_emb["dimensions"],
#             sparse_embedding_values=query_sparse_emb["values"],
#             rrf_ranking_alpha=0.5
#         )

#         response = my_index_endpoint.find_neighbors(
#             deployed_index_id=DEPLOYED_INDEX_ID,
#             queries=[hybrid_query],
#             num_neighbors=3
#         )
#         # Get IDs automatically
#         result_ids = [str(match.id) for match in response[0]]
        
#         # Lookup texts using id_to_text.json mapping
#         retrieved_texts = [id_to_text.get(rid, f"[NO CHUNK TEXT FOR {rid}]") for rid in result_ids]
#         context_str = "\n".join(retrieved_texts)
#         return context_str
#     except Exception as e:
#         print(f"Error in retrieve_context: {e}")
#         return ""

# from langchain_openai import ChatOpenAI
# from langchain.prompts import PromptTemplate
# from langchain.schema import StrOutputParser

# llm = ChatOpenAI(model="gpt-4", temperature=0.2)
# template = """
# You are a helpful and respectful public health assistant named Arogya Sahayak.
# You provide accurate health information based on official government guidelines and medical sources.
# Always prioritize safety and recommend consulting healthcare professionals for serious concerns.

# CONTEXT:
# {context}

# QUESTION:
# {question}

# ANSWER:
# """
# prompt = PromptTemplate(template=template, input_variables=["context", "question"])

# def get_rag_response(query: str) -> str:
#     """enhcanced query"""
#     try:
#         original_query=query
#         detected_language=translator.detect_language(query)
#         if detected_language == 'hi':
#             print(f"Hindi detected. Translating query to English...")
#             english_query = translator.translate_to_english(query)
#         else:
#             english_query = query
#             print(f"Processing query in English: '{english_query}'")
#         retrieved_context = retrieve_context(query)

#         if not retrieved_context:
#             error_msg="I am sorry, but I could not find any relevant information in my official sources for your query."
#             if detected_language == 'hi':
#                 error_msg = translator.translate_to_hindi(error_msg)
#             return error_msg
        
            
#         llm_chain = prompt | llm | StrOutputParser()
#         response = llm_chain.invoke({
#             "context": retrieved_context,
#             "question": english_query
#         })
#         if detected_language=='hi':
#             print(f"translatinginenglish")
#             final_response=translator.translate_to_hindi(english_response)
#     except Exception as e:
#         print(f"Error during RAG chain execution: {e}")
#         return "I am sorry, I am having trouble processing your request right now."
        

# def test_rag_pipeline():
#     test_query = "What are the symptoms of dengue fever?"
#     print(f"Testing with query: {test_query}")
#     response = get_rag_response(test_query)
#     print(f"Response: {response}")

# if __name__ == "__main__":
#     test_rag_pipeline()
# ragpipeline.py
# import os
# import json
# import openai
# import pickle
# from google.cloud import aiplatform
# from vertexai.preview.language_models import TextEmbeddingModel
# from langchain_openai import ChatOpenAI
# from langchain.prompts import PromptTemplate
# from langchain.schema import StrOutputParser

# import os
# import sys # Required if you want to check the OS environment dynamically

# PROJECT_ID = "project-api-465507"
# # ... (INDEX_ENDPOINT_ID and DEPLOYED_INDEX_ID definitions)

# # 1. Determine the correct path dynamically (best practice)
# if sys.platform.startswith('win') and os.getenv('APPDATA'):
#     # Path for Windows users where gcloud often saves credentials
#     ADC_PATH = os.path.join(os.getenv('APPDATA'), 'gcloud', 'application_default_credentials.json')
# else:
#     # Standard fallback for Linux/Mac
#     ADC_PATH = os.path.expanduser("~/.config/gcloud/application_default_credentials.json")


# # 2. Set environment variables
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = ADC_PATH
# os.environ["GOOGLE_CLOUD_PROJECT"] = PROJECT_ID
# os.environ["CLOUDSDK_CORE_PROJECT"] = PROJECT_ID

# # --- DEBUG LINE (KEEP THIS TO VERIFY) ---
# print(f"DEBUG: Looking for ADC file at: {os.environ['GOOGLE_APPLICATION_CREDENTIALS']}")
# # --- END DEBUG LINE ---


# # Set OpenAI API Key (strongly recommend moving the key out of code)
# openai.api_key = os.environ.get("OPENAI_API_KEY")


# # --- 2. INITIALIZE TRANSLATION SERVICE (Requires Google Cloud Translate API) ---
# translator = None
# try:
#     from translator import TranslationService
#     # This is the first call that uses the ADC credentials
#     translator = TranslationService(project_id=PROJECT_ID)
#     print("✓ Translation service initialized successfully.")
# except ImportError as e:
#     print(f"Warning: Could not import TranslationService: {e}")
#     print("Translation features will be disabled.")
# except Exception as e:
#     # If the ADC is bad, this is where the script throws the DefaultCredentialsError
#     print(f"❌ FATAL WARNING: Could not initialize TranslationService: {e}")
#     print("Translation features will be disabled. Check your local ADC setup (gcloud auth application-default login).")
#     # Note: If this fails due to ADC, the Vertex AI initialization below might also fail.


# # --- 3. LOAD LOCAL DATA & INITIALIZE VERTEX AI (Requires Vertex AI API) ---
# print("Loading TF-IDF vectorizer...")
# try:
#     with open('tfidf_vectorizer.pkl', 'rb') as f:
#         vectorizer = pickle.load(f)
# except FileNotFoundError as e:
#     print(f"❌ Error: tfidf_vectorizer.pkl not found: {e}")
#     raise

# try:
#     with open("rag_sources/id_to_text.json", "r", encoding="utf-8") as f:
#         id_to_text = json.load(f)
#     print("✓ ID to text mapping loaded successfully")
# except Exception as e:
#     print(f"❌ Error loading ID mapping: {e}")
#     raise

# # Initialize Vertex AI clients
# try:
#     # This also uses the ADC credentials
#     embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
#     aiplatform.init(project=PROJECT_ID, location=REGION)
#     print(f"✓ RAG Pipeline Configuration Loaded for project: {PROJECT_ID}")
# except Exception as e:
#     print(f"❌ FATAL ERROR: Vertex AI initialization failed: {e}")
#     print("Check if Vertex AI API is enabled and your ADC is valid.")
#     raise # Critical failure, stop here


# # --- 4. EMBEDDING FUNCTIONS ---

# def get_dense_embedding(text: str):
#     """Generate dense embeddings for text"""
#     try:
#         return embedding_model.get_embeddings([text])[0].values
#     except Exception as e:
#         print(f"Error generating dense embedding: {e}")
#         raise

# def get_sparse_embedding(text: str):
#     """Generate sparse embeddings using TF-IDF"""
#     try:
#         tfidf_vector = vectorizer.transform([text])
#         return {
#             "values": [float(val) for val in tfidf_vector.data],
#             "dimensions": [int(dim) for dim in tfidf_vector.indices]
#         }
#     except Exception as e:
#         print(f"Error generating sparse embedding: {e}")
#         raise

# # --- 5. RETRIEVAL FUNCTION ---

# def retrieve_context(query_text: str):
#     """Retrieve relevant context using hybrid search"""
#     from google.cloud.aiplatform.matching_engine.matching_engine_index_endpoint import HybridQuery
    
#     print(f"Retrieving context for query: '{query_text}'")
#     try:
#         my_index_endpoint = aiplatform.MatchingEngineIndexEndpoint(index_endpoint_name=INDEX_ENDPOINT_ID)
        
#         # We use the English query here, as the index is likely English based
#         query_dense_emb = get_dense_embedding(query_text) 
#         query_sparse_emb = get_sparse_embedding(query_text)
        
#         hybrid_query = HybridQuery(
#             dense_embedding=query_dense_emb,
#             sparse_embedding_dimensions=query_sparse_emb["dimensions"],
#             sparse_embedding_values=query_sparse_emb["values"],
#             rrf_ranking_alpha=0.5
#         )
        
#         response = my_index_endpoint.find_neighbors(
#             deployed_index_id=DEPLOYED_INDEX_ID,
#             queries=[hybrid_query],
#             num_neighbors=3
#         )
#         result_ids = [str(match.id) for match in response[0]]
#         retrieved_texts = [id_to_text.get(rid, f"[NO CHUNK TEXT FOR {rid}]") for rid in result_ids]
#         context_str = "\n".join(retrieved_texts)
#         return context_str
#     except Exception as e:
#         print(f"Error in retrieve_context: {e}")
#         return ""

# # --- 6. LLM SETUP ---

# # Initialize LLM with error handling
# try:
#     llm = ChatOpenAI(model="gpt-4", temperature=0.2)
#     print("✓ ChatOpenAI LLM initialized successfully")
# except Exception as e:
#     print(f"Warning: Could not initialize ChatOpenAI: {e}")
#     llm = None

# template = """
# You are a helpful and respectful public health assistant named Arogya Sahayak.
# You provide accurate health information based on official government guidelines and medical sources.
# Always prioritize safety and recommend consulting healthcare professionals for serious concerns.

# CONTEXT:
# {context}

# QUESTION:
# {question}

# ANSWER:
# """
# prompt = PromptTemplate(template=template, input_variables=["context", "question"])

# # --- 7. RAG RESPONSE FUNCTION ---

# def get_rag_response(query: str) -> str:
#     """
#     Enhanced RAG response function with translation support
#     """
#     # Initialize variables at function start 
#     detected_language = 'en'  # Default to English
#     english_query = query
    
#     try:
#         if llm is None:
#             return "Sorry, the AI service (LLM) is currently unavailable."
        
#         # Step 1: Language detection and translation 
#         if translator is not None:
#             try:
#                 detected_language = translator.detect_language(query)
#                 print(f"Detected language: {detected_language}")
                
#                 if detected_language == 'hi':
#                     print("Hindi detected. Translating query to English...")
#                     # Translate original query for RAG lookup
#                     english_query = translator.translate_to_english(query, detected_language)
#                 else:
#                     english_query = query
#             except Exception as trans_error:
#                 print(f"Translation preprocessing error: {trans_error}. Proceeding with original query.")
#                 detected_language = 'en'
#                 english_query = query
        
#         print(f"Processing query (for RAG lookup) in English: '{english_query}'")
        
#         # Step 2: Retrieve Context (using the potentially translated English query)
#         retrieved_context = retrieve_context(english_query)
        
#         if not retrieved_context:
#             error_msg = "I am sorry, but I could not find any relevant information in my official sources for your query."
#             if translator is not None and detected_language == 'hi':
#                 try:
#                     error_msg = translator.translate_to_hindi(error_msg)
#                 except Exception:
#                     pass
#             return error_msg
        
#         # Step 3: Get response from LLM (in English)
#         llm_chain = prompt | llm | StrOutputParser()
#         english_response = llm_chain.invoke({
#             "context": retrieved_context,
#             "question": english_query
#         })
        
#         # Step 4: Translate response back if needed
#         final_response = english_response
#         if translator is not None and detected_language == 'hi':
#             try:
#                 print("Translating response back to Hindi...")
#                 final_response = translator.translate_to_hindi(english_response)
#             except Exception as trans_error:
#                 print(f"Error translating response to Hindi: {trans_error}")
#                 # Fall back to English response
#                 final_response = english_response
                
#         return final_response
        
#     except Exception as e:
#         print(f"Error during RAG chain execution: {e}")
#         error_msg = "I am sorry, I am having trouble processing your request right now."
        
#         # Translate error message if original query was Hindi
#         if translator is not None and detected_language == 'hi':
#             try:
#                 error_msg = translator.translate_to_hindi(error_msg)
#             except Exception:
#                 pass
        
#         return error_msg

# # --- 8. TEST FUNCTION ---

# def test_rag_pipeline():
#     """Test function with better error handling"""
#     print("=" * 60)
#     print("TESTING RAG PIPELINE")
#     print("=" * 60)
    
#     # Test with English
#     test_query_en = "What are the symptoms of dengue fever?"
#     print(f"\n1. Testing English query: {test_query_en}")
#     try:
#         response_en = get_rag_response(test_query_en)
#         print(f"✓ English Response: {response_en}")
#     except Exception as e:
#         print(f"❌ Error with English query: {e}")
    
#     print("-" * 50)
    
#     # Test with Hindi (only if translator is available)
#     if translator is not None:
#         test_query_hi = "डेंगू बुखार के लक्षण क्या हैं?"
#         print(f"\n2. Testing Hindi query: {test_query_hi}")
#         try:
#             response_hi = get_rag_response(test_query_hi)
#             print(f"✓ Hindi Response: {response_hi}")
#         except Exception as e:
#             print(f"❌ Error with Hindi query: {e}")
#     else:
#         print("\n2. Skipping Hindi test - translator not available")
    
#     print("=" * 60)

# if __name__ == "__main__":
#     test_rag_pipeline()
# import os
# import json
# import openai
# import pickle
# import sys  # Required for OS detection
# from google.cloud import aiplatform
# from vertexai.preview.language_models import TextEmbeddingModel
# from langchain_openai import ChatOpenAI
# from langchain.prompts import PromptTemplate
# from langchain.schema import StrOutputParser

# # --- 1. CONFIGURATION ---
# PROJECT_ID = "project-api-465507"
# REGION = "asia-south1"  # Make sure REGION is defined
# INDEX_ENDPOINT_ID = "projects/154508458210/locations/asia-south1/indexEndpoints/1506682773774008320"
# DEPLOYED_INDEX_ID = "deployed_hybrid_index_09292340"

# # 1. Determine the correct ADC path dynamically (best practice)
# if sys.platform.startswith('win') and os.getenv('APPDATA'):
#     # Path for Windows users where gcloud often saves credentials
#     ADC_PATH = os.path.join(os.getenv('APPDATA'), 'gcloud', 'application_default_credentials.json')
# else:
#     # Standard fallback for Linux/Mac (Cloud Shell uses this)
#     ADC_PATH = os.path.expanduser("~/.config/gcloud/application_default_credentials.json")

# # 2. Set environment variables
# os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = ADC_PATH
# os.environ["GOOGLE_CLOUD_PROJECT"] = PROJECT_ID
# os.environ["CLOUDSDK_CORE_PROJECT"] = PROJECT_ID

# # --- DEBUG LINE (KEEP THIS TO VERIFY) ---
# print(f"DEBUG: Looking for ADC file at: {os.environ['GOOGLE_APPLICATION_CREDENTIALS']}")
# print(f"DEBUG: ADC file exists: {os.path.exists(ADC_PATH)}")
# # --- END DEBUG LINE ---

# # Set OpenAI API Key (strongly recommend moving the key out of code)
# openai.api_key = os.environ.get("OPENAI_API_KEY")

# # --- 2. INITIALIZE TRANSLATION SERVICE (Requires Google Cloud Translate API) ---
# translator = None
# try:
#     from translator import TranslationService
#     # This is the first call that uses the ADC credentials
#     translator = TranslationService(project_id=PROJECT_ID)
#     print("✓ Translation service initialized successfully.")
# except ImportError as e:
#     print(f"Warning: Could not import TranslationService: {e}")
#     print("Translation features will be disabled.")
# except Exception as e:
#     # If the ADC is bad, this is where the script throws the DefaultCredentialsError
#     print(f"❌ FATAL WARNING: Could not initialize TranslationService: {e}")
#     print("Translation features will be disabled. Check your local ADC setup (gcloud auth application-default login).")
#     # Note: If this fails due to ADC, the Vertex AI initialization below might also fail.

# # --- 3. LOAD LOCAL DATA & INITIALIZE VERTEX AI (Requires Vertex AI API) ---
# print("Loading TF-IDF vectorizer...")
# try:
#     with open('tfidf_vectorizer.pkl', 'rb') as f:
#         vectorizer = pickle.load(f)
#     print("✓ TF-IDF vectorizer loaded successfully")
# except FileNotFoundError as e:
#     print(f"❌ Error: tfidf_vectorizer.pkl not found: {e}")
#     raise

# try:
#     with open("rag_sources/id_to_text.json", "r", encoding="utf-8") as f:
#         id_to_text = json.load(f)
#     print("✓ ID to text mapping loaded successfully")
# except Exception as e:
#     print(f"❌ Error loading ID mapping: {e}")
#     raise

# # Initialize Vertex AI clients - FIXED ORDER
# try:
#     # 1. Initialize the AI Platform SDK first
#     aiplatform.init(project=PROJECT_ID, location=REGION)
#     print(f"✓ AI Platform SDK initialized for project: {PROJECT_ID}")

#     # 2. THEN load the model (which uses the context set above)
#     embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004") 
#     print("✓ TextEmbeddingModel loaded successfully.")
    
# except Exception as e:
#     print(f"❌ FATAL ERROR: Vertex AI initialization failed: {e}")
#     print("Check if Vertex AI API is enabled and your ADC is valid.")
#     raise # Critical failure, stop here

# # --- 4. EMBEDDING FUNCTIONS ---

# def get_dense_embedding(text: str):
#     """Generate dense embeddings for text"""
#     try:
#         return embedding_model.get_embeddings([text])[0].values
#     except Exception as e:
#         print(f"Error generating dense embedding: {e}")
#         raise

# def get_sparse_embedding(text: str):
#     """Generate sparse embeddings using TF-IDF"""
#     try:
#         tfidf_vector = vectorizer.transform([text])
#         return {
#             "values": [float(val) for val in tfidf_vector.data],
#             "dimensions": [int(dim) for dim in tfidf_vector.indices]
#         }
#     except Exception as e:
#         print(f"Error generating sparse embedding: {e}")
#         raise

# # --- 5. RETRIEVAL FUNCTION ---

# def retrieve_context(query_text: str):
#     """Retrieve relevant context using hybrid search"""
#     from google.cloud.aiplatform.matching_engine.matching_engine_index_endpoint import HybridQuery
    
#     print(f"Retrieving context for query: '{query_text}'")
#     try:
#         my_index_endpoint = aiplatform.MatchingEngineIndexEndpoint(index_endpoint_name=INDEX_ENDPOINT_ID)
        
#         # We use the English query here, as the index is likely English based
#         query_dense_emb = get_dense_embedding(query_text) 
#         query_sparse_emb = get_sparse_embedding(query_text)
        
#         hybrid_query = HybridQuery(
#             dense_embedding=query_dense_emb,
#             sparse_embedding_dimensions=query_sparse_emb["dimensions"],
#             sparse_embedding_values=query_sparse_emb["values"],
#             rrf_ranking_alpha=0.5
#         )
        
#         response = my_index_endpoint.find_neighbors(
#             deployed_index_id=DEPLOYED_INDEX_ID,
#             queries=[hybrid_query],
#             num_neighbors=3
#         )
#         result_ids = [str(match.id) for match in response[0]]
#         retrieved_texts = [id_to_text.get(rid, f"[NO CHUNK TEXT FOR {rid}]") for rid in result_ids]
#         context_str = "\n".join(retrieved_texts)
#         return context_str
#     except Exception as e:
#         print(f"Error in retrieve_context: {e}")
#         return ""

# # --- 6. LLM SETUP ---

# # Initialize LLM with error handling
# try:
#     llm = ChatOpenAI(model="gpt-4", temperature=0.2)
#     print("✓ ChatOpenAI LLM initialized successfully")
# except Exception as e:
#     print(f"Warning: Could not initialize ChatOpenAI: {e}")
#     llm = None

# template = """
# You are a helpful and respectful public health assistant named Arogya Sahayak.
# You provide accurate health information based on official government guidelines and medical sources.
# Always prioritize safety and recommend consulting healthcare professionals for serious concerns.

# CONTEXT:
# {context}

# QUESTION:
# {question}

# ANSWER:
# """
# prompt = PromptTemplate(template=template, input_variables=["context", "question"])

# # --- 7. RAG RESPONSE FUNCTION ---

# def get_rag_response(query: str) -> str:
#     """
#     Enhanced RAG response function with translation support
#     """
#     # Initialize variables at function start 
#     detected_language = 'en'  # Default to English
#     english_query = query
    
#     try:
#         if llm is None:
#             return "Sorry, the AI service (LLM) is currently unavailable."
        
#         # Step 1: Language detection and translation 
#         if translator is not None:
#             try:
#                 detected_language = translator.detect_language(query)
#                 print(f"Detected language: {detected_language}")
                
#                 if detected_language == 'hi':
#                     print("Hindi detected. Translating query to English...")
#                     # Translate original query for RAG lookup
#                     english_query = translator.translate_to_english(query, detected_language)
#                 else:
#                     english_query = query
#             except Exception as trans_error:
#                 print(f"Translation preprocessing error: {trans_error}. Proceeding with original query.")
#                 detected_language = 'en'
#                 english_query = query
        
#         print(f"Processing query (for RAG lookup) in English: '{english_query}'")
        
#         # Step 2: Retrieve Context (using the potentially translated English query)
#         retrieved_context = retrieve_context(english_query)
        
#         if not retrieved_context:
#             error_msg = "I am sorry, but I could not find any relevant information in my official sources for your query."
#             if translator is not None and detected_language == 'hi':
#                 try:
#                     error_msg = translator.translate_to_hindi(error_msg)
#                 except Exception:
#                     pass
#             return error_msg
        
#         # Step 3: Get response from LLM (in English)
#         llm_chain = prompt | llm | StrOutputParser()
#         english_response = llm_chain.invoke({
#             "context": retrieved_context,
#             "question": english_query
#         })
        
#         # Step 4: Translate response back if needed
#         final_response = english_response
#         if translator is not None and detected_language == 'hi':
#             try:
#                 print("Translating response back to Hindi...")
#                 final_response = translator.translate_to_hindi(english_response)
#             except Exception as trans_error:
#                 print(f"Error translating response to Hindi: {trans_error}")
#                 # Fall back to English response
#                 final_response = english_response
                
#         return final_response
        
#     except Exception as e:
#         print(f"Error during RAG chain execution: {e}")
#         error_msg = "I am sorry, I am having trouble processing your request right now."
        
#         # Translate error message if original query was Hindi
#         if translator is not None and detected_language == 'hi':
#             try:
#                 error_msg = translator.translate_to_hindi(error_msg)
#             except Exception:
#                 pass
        
#         return error_msg

# # --- 8. TEST FUNCTION ---

# def test_rag_pipeline():
#     """Test function with better error handling"""
#     print("=" * 60)
#     print("TESTING RAG PIPELINE")
#     print("=" * 60)
    
#     # Test with English
#     test_query_en = "What are the symptoms of dengue fever?"
#     print(f"\n1. Testing English query: {test_query_en}")
#     try:
#         response_en = get_rag_response(test_query_en)
#         print(f"✓ English Response: {response_en}")
#     except Exception as e:
#         print(f"❌ Error with English query: {e}")
    
#     print("-" * 50)
    
#     # Test with Hindi (only if translator is available)
#     if translator is not None:
#         test_query_hi = "डेंगू बुखार के लक्षण क्या हैं?"
#         print(f"\n2. Testing Hindi query: {test_query_hi}")
#         try:
#             response_hi = get_rag_response(test_query_hi)
#             print(f"✓ Hindi Response: {response_hi}")
#         except Exception as e:
#             print(f"❌ Error with Hindi query: {e}")
#     else:
#         print("\n2. Skipping Hindi test - translator not available")
    
#     print("=" * 60)

# if __name__ == "__main__":
#     test_rag_pipeline()

import os
import json
import openai
import pickle
import sys
from google.cloud import aiplatform
from vertexai.preview.language_models import TextEmbeddingModel
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema import StrOutputParser

# --- 1. CONFIGURATION ---
PROJECT_ID = "project-api-465507"
REGION = "asia-south1"
INDEX_ENDPOINT_ID = "projects/154508458210/locations/asia-south1/indexEndpoints/1506682773774008320"
DEPLOYED_INDEX_ID = "deployed_hybrid_index_09292340"

# ADC path detection (cross-platform)
if sys.platform.startswith('win') and os.getenv('APPDATA'):
    ADC_PATH = os.path.join(os.getenv('APPDATA'), 'gcloud', 'application_default_credentials.json')
else:
    ADC_PATH = os.path.expanduser("~/.config/gcloud/application_default_credentials.json")

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = ADC_PATH
os.environ["GOOGLE_CLOUD_PROJECT"] = PROJECT_ID
os.environ["CLOUDSDK_CORE_PROJECT"] = PROJECT_ID

print(f"DEBUG: Looking for ADC file at: {os.environ['GOOGLE_APPLICATION_CREDENTIALS']}")
print(f"DEBUG: ADC file exists: {os.path.exists(ADC_PATH)}")

# Set OpenAI API Key
openai.api_key = os.environ.get("OPENAI_API_KEY")
if not openai.api_key:
    raise ValueError("OPENAI_API_KEY environment variable is not set")

# --- 2. DATA LOAD & VERTEX AI INIT ---
print("Loading TF-IDF vectorizer...")
try:
    with open('tfidf_vectorizer.pkl', 'rb') as f:
        vectorizer = pickle.load(f)
    print("✓ TF-IDF vectorizer loaded successfully")
except FileNotFoundError as e:
    print(f"❌ Error: tfidf_vectorizer.pkl not found: {e}")
    raise

try:
    with open("rag_sources/id_to_text.json", "r", encoding="utf-8") as f:
        id_to_text = json.load(f)
    print("✓ ID to text mapping loaded successfully")
except Exception as e:
    print(f"❌ Error loading ID mapping: {e}")
    raise

try:
    aiplatform.init(project=PROJECT_ID, location=REGION)
    print(f"✓ AI Platform SDK initialized for project: {PROJECT_ID}")
    embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004") 
    print("✓ TextEmbeddingModel loaded successfully.")
except Exception as e:
    print(f"❌ FATAL ERROR: Vertex AI initialization failed: {e}")
    print("Check if Vertex AI API is enabled and your ADC is valid.")
    raise

# --- 3. EMBEDDING FUNCTIONS ---
def get_dense_embedding(text: str):
    try:
        return embedding_model.get_embeddings([text])[0].values
    except Exception as e:
        print(f"Error generating dense embedding: {e}")
        raise

def get_sparse_embedding(text: str):
    try:
        tfidf_vector = vectorizer.transform([text])
        return {
            "values": [float(val) for val in tfidf_vector.data],
            "dimensions": [int(dim) for dim in tfidf_vector.indices]
        }
    except Exception as e:
        print(f"Error generating sparse embedding: {e}")
        raise

# --- 4. RETRIEVAL FUNCTION ---
def retrieve_context(query_text: str):
    from google.cloud.aiplatform.matching_engine.matching_engine_index_endpoint import HybridQuery
    print(f"Retrieving context for query: '{query_text}'")
    try:
        my_index_endpoint = aiplatform.MatchingEngineIndexEndpoint(index_endpoint_name=INDEX_ENDPOINT_ID)
        query_dense_emb = get_dense_embedding(query_text) 
        query_sparse_emb = get_sparse_embedding(query_text)
        hybrid_query = HybridQuery(
            dense_embedding=query_dense_emb,
            sparse_embedding_dimensions=query_sparse_emb["dimensions"],
            sparse_embedding_values=query_sparse_emb["values"],
            rrf_ranking_alpha=0.5
        )
        response = my_index_endpoint.find_neighbors(
            deployed_index_id=DEPLOYED_INDEX_ID,
            queries=[hybrid_query],
            num_neighbors=3
        )
        result_ids = [str(match.id) for match in response[0]]
        retrieved_texts = [id_to_text.get(rid, f"[NO CHUNK TEXT FOR {rid}]") for rid in result_ids]
        context_str = "\n".join(retrieved_texts)
        return context_str
    except Exception as e:
        print(f"Error in retrieve_context: {e}")
        return ""

# --- 5. LLM SETUP ---
try:
    llm = ChatOpenAI(model="gpt-4", temperature=0.2)
    print("✓ ChatOpenAI LLM initialized successfully")
except Exception as e:
    print(f"Warning: Could not initialize ChatOpenAI: {e}")
    llm = None

template = """
You are a helpful and respectful public health assistant named Arogya Sahayak.
You provide accurate health information based on official government guidelines and medical sources.
Always prioritize safety and recommend consulting healthcare professionals for serious concerns.

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""
prompt = PromptTemplate(template=template, input_variables=["context", "question"])

# --- 6. RAG RESPONSE (ENGLISH ONLY) ---
def get_rag_response(query: str) -> str:
    try:
        if llm is None:
            return "Sorry, the AI service (LLM) is currently unavailable."
        print(f"Processing query: '{query}'")
        retrieved_context = retrieve_context(query)
        if not retrieved_context:
            return "I am sorry, but I could not find any relevant information in my official sources for your query."
        llm_chain = prompt | llm | StrOutputParser()
        response = llm_chain.invoke({
            "context": retrieved_context,
            "question": query
        })
        return response
    except Exception as e:
        print(f"Error during RAG chain execution: {e}")
        return "I am sorry, I am having trouble processing your request right now."

# --- 7. TEST FUNCTION ---
def test_rag_pipeline():
    print("=" * 60)
    print("TESTING RAG PIPELINE")
    print("=" * 60)
    test_query_en = "What are the symptoms of dengue fever?"
    print(f"\n1. Testing English query: {test_query_en}")
    try:
        response_en = get_rag_response(test_query_en)
        print(f"✓ English Response: {response_en}")
    except Exception as e:
        print(f"❌ Error with English query: {e}")
    print("=" * 60)

if __name__ == "__main__":
    test_rag_pipeline()
