## HashiCorp Password vault, Oracle Key Management, FastApi, Wireguard, Ngrok, Radius demo 

### Introduction 

HashiCorp Vault is a useful tool for developers to securely store system configurations, API keys, database passwords, webhooks, JWT secret keys, and other sensitive application settings. It allows you to keep configuration separate from source code, ensuring that the same codebase can run consistently across Development, UAT, Staging, and Production environments.

While enterprise key-management systems used by big tech companies are excellent (AWS, Google, Azure), they can be excessive for small to medium-sized applications. To address the issue of Vault requiring manual unseal on each reboot, this tool provides a lightweight script that automatically unseals the Vault using Oracle Key Management System.

With ACL policies and individual tokens per application, HashiCorp Vault supports regular rotation of API keys, passwords, and hash keys without needing to redeploy the application.


### Requirements for WSL 2:

- Windows 10 version 1903 or higher (Build 18362+)
- Windows 11 (any version)
- Virtualization enabled in BIOS
- Hyper-V capable CPU

### WSL Check

1. Verify WSL Status

First, check if Windows Subsystem for Linux (WSL) is enabled.

Press the Windows Key + R shortcut.

Type appwiz.cpl and press Enter to open "Programs and Features."

Check your current WSL version in the terminal:
```bash
wsl --version
```
If your version is less than 2, update to the latest stable version:
```bash
wsl --update
```
If you do not have Ubuntu 24.04 installed in your WSL environment, run the following command to install it: 
```bash 
wsl --install -d ubuntu-24.04
```
Once Ubuntu Linux has finished installing, the system will prompt you to create a username and password for your initial user account.

After logging in, use the following command to gain administrative (root) privileges:

```bash 
sudo su -
```
Note: You will be prompted to enter the password you created in the previous step to confirm root access.


Create a file in the sudoers directory to allow your current user to run sudo without a password, using the following command.
```bash 
pico /etc/sudoers.d/90-cloud-init-users
```

Add the following line to the file:
```bash 
your_username ALL=(ALL) NOPASSWD: ALL
```

install essential package
```bash
apt update
apt install -y unzip ssh
```
install uv
```bash
curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR="/usr/local/bin" sh
```

Follow the instructions in the accompanying YouTube video to download and set up the latest version of the Password Vault software.
```bash
https://developer.hashicorp.com/vault/install
```
Unzip the file and move the executable to /usr/local/bin/.
```bash
unzip vault-<youversion>.zip
mv vault /usr/local/bin
```
Check the Vault version.
```bash
vault --version
```
Create the dedicated Vault user.
```
sudo adduser --system --no-create-home --group vault
```
Create the Vault data directory.
```
sudo mkdir -p /etc/vault.d
sudo mkdir -p /var/lib/vault/data
```

Edit the vault.hcl configuration file.
```
pico /etc/vault.d/vault.hcl
```

Add the following line to the file:
```bash 
# Storage backend - file storage for simple setup
storage "file" {
  path = "/var/lib/vault/data"
}

# Listener for API and UI
listener "tcp" {
  address     = "127.0.0.1:8200"
  tls_disable = 1  # For development. Use TLS in production!
}

# API address
api_addr = "http://127.0.0.1:8200"

# UI
ui = true

# Disable mlock if not running as root
disable_mlock = true
```

Set up the necessary folder permissions.
```
chown -R vault:vault /etc/vault.d 
chown -R vault:vault /var/lib/vault 
chmod 750 /etc/vault.d 
chmod 750 /var/lib/vault
```

Set up the Vault service file.
```
pico /etc/systemd/system/vault.service
```

Add the following line to the file:
```
[Unit]
Description=HashiCorp Vault
Documentation=https://www.vaultproject.io/docs/
Requires=network-online.target
After=network-online.target

[Service]
Type=notify
User=vault
Group=vault
ExecStart=/usr/local/bin/vault server -config=/etc/vault.d/vault.hcl
ExecReload=/bin/kill -HUP $MAINPID
KillMode=process
Restart=on-failure
RestartSec=5
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
```

Set up and activate the environment variables. 
```
echo 'export VAULT_ADDR="http://127.0.0.1:8200"' >> ~/.bashrc
. ~/.bashrc
```

Activate and enable the service in one shot.
```
sudo systemctl daemon-reload 
sudo systemctl enable vault 
sudo systemctl start vault 
sudo systemctl status vault
```

Initialize the root token and unseal keys.
```
vault operator init
```

Remember to store all tokens and unseal keys in a safe location.
Follow the instructions in the YouTube video on how to create an API key in Oracle Cloud and configure the file.

Add the fastapi user under the root account (using a simple method).
```
adduser fastapi
mkdir -p /var/log/python
chown fastapi:fastapi -R /var/log/python
```

Change the user context to fastapi.
```
sudo su - fastapi
```

Clone my small script to automatically unseal Vault.
```
mkdir git
cd git
git clone https://github.com/edwinwcw2021/vaultdemo.git
cd vaultdemo
```

Run uv sync to install dependencies.
```
uv sync
```

Follow the video instructions to configure the private key.
```
mkdir ~/.oci
cp config ~/.oci
cd ~/.oci
pico config
```

Modify the key configuration file as follows:
```
key_file=/home/fastapi/.oci/private.pem
```

Copy the downloaded private.pem and public.pem files to the .oci folder (if you rename them).
```
cp /mnt/c/<your download folder>/private.pem .
cp /mnt/c/<your download folder>/public.pem .
```

Go to the script home directory to test the setup.
```
. .venv/bin/activate
un run main.py
```
If you see three lines of '0', the unsealing worked properly.


Activate and enable the service in one shot.
```
sudo su -
cp vaultunseal.service /etc/systemd/system/.
sudo systemctl daemon-reload 
sudo systemctl enable vaultunseal 
sudo systemctl start vaultunseal 
```

Test that Vault can unseal automatically using the following commands.
```
systemctl restart vault
```

Check vault status
```
sudo su -
vault status
```

Test the Access Control List (ACL) in your local test path.
```
path "secret/data/localtest" {
  capabilities = ["read","list"]
}
path "secret/metadata/localtest" {
  capabilities = ["read","list"]
}
```

Log in before generating the token.
```
vault login
```

Create a token for the application (Time-to-Live (TTL) is 60 days).
```
vault token create -policy=testing -ttl=60d
```

### Youtube / Rumble link

- [https://youtu.be/5VJ9-plfB84](https://youtu.be/5VJ9-plfB84)
- [https://rumble.com/v71p4w4-hashicorp-password-vault-oracle-key-management-fastapi-wireguard-ngrok-radi.html](https://rumble.com/v71p4w4-hashicorp-password-vault-oracle-key-management-fastapi-wireguard-ngrok-radi.html)

