from google.cloud import aiplatform
aiplatform.init(project="project-api-465507", location="asia-south1")
print([x.resource_name for x in aiplatform.MatchingEngineIndex.list()])
