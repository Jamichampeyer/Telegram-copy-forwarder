# Telegram Copy Forwarder v1.0.0
================================================================================

An asynchronous, automated Telegram copy-forwarding tool built with modular conditional logic. Designed for architectural flexibility, this utility includes an integrated rate-limiting mechanism that pauses execution after every 50 messages to mitigate risk and prevent operational blocks.

---
### PROJECT STATUS & KNOWN LIMITATIONS
--------------------------------------------------------------------------------
* **Active Development:** This project is actively maintained. Frequent patches, optimizations, and bug fixes should be expected.
* **Administrator Privileges:** Currently, the bot requires explicit administrator status in both the source and target channels. This dependency will be streamlined in upcoming releases.

---
### SETUP INSTRUCTIONS
================================================================================

#### [ STEP 1 ] Credentials and Authentication
--------------------------------------------------------------------------------
* **Telegram API Keys:** Navigate to [my.telegram.org/apps](https://my.telegram.org/apps) to generate and retrieve your **API ID** and **API Hash**.
* **Bot Token:** Generate a dedicated bot instance via [@BotFather](https://t.me/BotFather) on Telegram to obtain your **Bot Token** in your telegram client.

#### [ STEP 2 ] Channel Configuration
--------------------------------------------------------------------------------
* **Source Channel:** The origin chat or channel from which content is retrieved.
* **Target Channel:** The destination chat or channel where content is forwarded.
* **Permission Requirement:** Assign administrator permissions to your bot within both the source and target channels.

#### [ STEP 3 ] Message Range Parameters
--------------------------------------------------------------------------------
* **Identifier Extraction:** Telegram assigns a unique numeric ID to every media item, text message, and story. 
* **Link Parsing:** Copy the target message link and extract the numeric value at the end of the URL.
* **Range Definition:** Specify your starting message ID and your final threshold message ID within the configuration parameters to establish the forwarding scope.

---
### LICENSE
================================================================================
This project is licensed under the **Apache 2.0 License**. See the `LICENSE` file for details.
