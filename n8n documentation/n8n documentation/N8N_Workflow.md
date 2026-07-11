## Running
If everything is done from the [setup](#how-to-set-up) section is finished, you can run the program by running
```bash
docker run --name=<container_name> [options] -d docker.n8n.io/n8nio/n8n
```
then in a separate terminal
```bash
ngrok http 5678
```
Finally go to http://localhost:5678, log in, and toggle the ALE Calendar Sync workflow to Active.

## Flow
A brief overview of the automation's flow.

1) Every `x` minutes (default `x = 5`) the workflow executes. 
2) First it pulls the Notion database and filters the data so only entries with `GCal Synced` marked as false/unchecked are kept. 
3) For all these values, they run through the if node, which splits based on whether or not the data item contains a `GCal Event ID`.
    - If it does contain the event ID, it calls the Update Calendar Event node with the new data, and then writes back to the Notion database marking the entry as synced.
    - Otherwise it calls the Create Calendar Event node using the entry's data, then writes back to the Notion database marking the entry as synced and inserts the newly created event's ID.

## How To Set Up

### Installations

#### **ngrok**
To begin ngrok setup, follow [this link](https://dashboard.ngrok.com/get-started/setup/windows). Go through the account creation process until you reach a page that looks like this

![ngrok setup dashboard](images/ngrok-1.png)

Click on the download link. If you are on a platform other than Windows, click `Choose another platform` to change to your platform.

> There is a good chance that your download will be blocked by Windows Defender. This is a normal and expected outcome. To fix this, go into the Windows Defender program and unquarantine your download before continuing.

Next there is a command prompt that looks like
```bash
ngrok config add-authtoken <auth_token>
```
copy this and run it in your terminal. If the command fails, refer to the statement about Windows Defender and/or ask ChatGPT.

Finally, start ngrok by running
```bash
ngrok http 5678
```
in your terminal. You should see something like this:

![ngrok terminal](images/ngrok-2.png)

As you can see, there is a link on the `Forwarding` line that ends in `.ngrok-free.dev`. Copy this link and save it for later when setting up n8n. You can leave this terminal open as it will needed later.

#### **Notion Database**
- [Reference Video](https://www.youtube.com/watch?v=up2Wi3Y9a-4)

At this point, you should have a Notion account and workspace. Inside your workspace, click the `+` to Add a Page, then at the bottom of that new page, click `Database`, then `Empty Database`. You should now have a page that looks like this

![notion database](images/notion-1.png)

After this, you will build out the [shape of the data](#database-shape). Then, name the page. In the demo, we use `View of ALE Reservations Form`, but you can use any name as long as you swap the names later.

##### **Database Shape**
First, set the `Name` field to `Event Name`. After this I will list the column type and name of all the fields that need to be added.
- Checkbox, `If Checked then Cancelled`
- Date, `Event Date & Time`
- Formula, `Days Until`
    - Formula to use `dateBetween(prop("Event Date & Time"), now(), "days")`
- Number, `How many Desktops do you want reserved?`
- Number, `How many TVs do you want reserved?`
- Text, `Discord Tag`
- Button, `Button`
- Email, `Email`
- Phone Number, `Phone Number`
- Text, `Do you have any questions or concerns?`
- Number, `How many guests are you expecting?`
- Text, `What games do you expect to play? What platform?`
- Checkbox, `GCal Synced`
- Text, `GCal Event ID`

Congratulations, you now have a correctly formatted database!

#### **Google Calendar**
- [Reference Video](https://www.youtube.com/watch?v=uIgQ8CRfJN4)

Go to your [Google Calendar](https://calendar.google.com/) and create a new calendat with a name of your choosing. Don't forget the name you choose. I won't tell you how to make a new calendar.

Next, go to [Google Cloud](https://console.cloud.google.com/) and set up an account for that. Once youre in, create a new project in the top left corner. Once you're in your project, search "google calendar API" in the search bar. Click on it and then `Enable`. Once it is enabled, go to the Calendar API page by clicking `Manage`. You should now be in the `Enabled APIs and services` page. From here, look in the left management bar and click `Credentials`.

Once on the Credentials page, click on `Create Credentials` near the top of the page, then `OAuth client ID`. Choose an Application type of `Web application` then give it a name like `N8N Integration`. You can now click create. Make sure to save the `Client secret` if it provides one. Leave this page open, as we will return to finish setting this up when using n8n.

Finally, you will need to add a Test User for when adding the credentials to n8n. Go to https://console.cloud.google.com/auth/audience, make sure you are selected on the correct project, scroll to the bottom, click `Add users`, then add the Google email you will be using for the application.

#### **n8n**
First, install [Docker here](https://www.docker.com/products/docker-desktop/).

To install and set up n8n, start by following [this guide](https://docs.n8n.io/hosting/installation/docker/) except you will want to add another environment variable during the setup.

Add `WEBHOOK_URL=<your-ngrok-link>` as one of the environemnt variables, where you are using the link from the [ngrok setup](#ngrok) that you saved.

You can also create the Docker volume using the below command

```bash
docker run -d `
  --name n8n `
  -p 5678:5678 `
  -e N8N_HOST=localhost `
  -e N8N_PORT=5678 `
  -e WEBHOOK_URL=<your-ngrok-link> `
  -v $env:USERPROFILE\.n8n:/home/node/.n8n `
  n8nio/n8n
```

Now you have n8n installed!

### Initializing n8n
Now that you have all of the requirements installed and configured, we can move on to actually creating the automation workflow!

Start the n8n instance either by hitting the start button on Docker Desktop, or running

```bash
docker run --name=<container_name> [options] -d docker.n8n.io/n8nio/n8n
```

in your terminal.

Once the container has spun up, go to http://localhost:5678 where you will be greeted with a login screen. From here follow through the account creation process until you get to a page that looks like this. Yours will not have the `My workflow` item.

![n8n homepage](images/n8n-1.png)

From here, click on the `˅` button next to `Create Workflow`. In this dropdown click `Create Credential`. You should see a dialog with a search bar. In this bar search for `Notion API` and click on it. Make sure to NOT click on the OAuth2 option. Now you will see a dialog like this.

![n8n credential creation](images/n8n-2.png)

Pause on this screen, and go to https://www.notion.so/profile/integrations and click `New integration`. You can name it what you want, but the Associated Workspace should be the same your Notion database is in. Leave the Type as Internal. Create the integration. Copy the `Internal Integration Secret` and return to n8n. On the n8n page paste the value in the `Internal Integration Secret` field. Leave the Allowed HTTP Request Domains to `All`.

Next, create a new credential on the n8n and search for `Google Calendar OAuth2 API` and select that. Copy the `OAuth Redirect URL` and return to the Google Cloud OAuth 2.0 Client ID you created under Credentials. Under this page, click `Add URI` and paste the link you copied here. Next copy the Client ID field under Additional Information. Return to n8n and paste this in the respective field. Also retrieve the Client secret you copied earlier and paste that into n8n. If you didn't get a client secret, create one by clicking `Add secret` under additional information.

With that, you should be good to go on to creating the actual workflow!

### Creating the Workflow
Now we can move on to actually creating the workflow! Firstly, click `Create Workflow`. You should now see a blank workspace.

In the top right corner you should see 3 dots (`...`). Click on it, then select `Import from File` and choose the `ALE Calendar Sync.json` file provided in this folder.

You should now have a view that looks like this

![imported workflow](images/n8n-3.png)

As you can see, there are a few `!` warnings. Let's address those.

For the `Get a database page`, click into the node. Under `Credential to connect with` select the Notion API credential you created previously. Under the `Database` section, select `From List` from the dropdown, and then select the database page you created. Finally, under the `Property Name or ID` section under `Filters`, hover over the box. You should see two options of `Fixed` or `Expression`. Make sure it is selected as `Expression`.

Next, under both the `Create an event` and `Update and event` nodes, enter the node, and for the `Credential to connect with` select the Google Calendar API credential you created previously. Then under `Calendar`, select `From List` from the dropdown and select the calendar you created previously.

Finally, for both `Update With New Event` and `Update Existing Event` enter the node. Under `Credential to connect with` select the Notion API credential you created previously. Then under the `Filters` section, any fields that are giving `!`, hover over the box. You should see two options of `Fixed` or `Expression`. Make sure it is selected as `Expression`.

Now you should be all set! On the top of the page there is a toggle next to `Inactive`. Click on this to start running the workflow indefinitely.

If you want to change how often the automation polls the APIs, enter the `Schedule Trigger` node and change the time.