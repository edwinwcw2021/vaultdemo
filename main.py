import oci, os, base64, subprocess
from dotenv import load_dotenv

config = oci.config.from_file()
vaults_client = oci.vault.VaultsClient(config) 
secrets_client = oci.secrets.SecretsClient(config)

load_dotenv()
COMPARTMENT_OCID = os.getenv("COMPARTMENT_OCID")

def unseal_vault(unseal_key: str) -> bool:
  try:
    result = subprocess.run(
      ['vault', 'operator', 'unseal', unseal_key],
      capture_output=True,
      text=True,
      timeout=10
    )
    print(result.returncode)
    return result.returncode == 0
  except Exception as e:
    print(f"Error unsealing vault: {e}")
    return False    

def GetKeyContentByOCID(SECRET_OCID):
  get_secret_bundle_response = secrets_client.get_secret_bundle(SECRET_OCID)
  
  encoded_content = get_secret_bundle_response.data.secret_bundle_content.content # type: ignore
  decoded_secret = base64.b64decode(encoded_content).decode('utf-8')  
  return decoded_secret

def GetAllUnseal():
  for i in range(1,4):
    UnsealID = os.getenv(f"UnsealID{i}")  
    #print(UnsealID)
    content = GetKeyContentByOCID(UnsealID)
    #print(content)
    unseal_vault(content)
 
GetAllUnseal()
 
