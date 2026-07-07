import { useEffect } from 'react'
import { useAuth } from '../auth/AuthContext'

// IBM watsonx Orchestrate embedded web chat.
// Reference: https://developer.watson-orchestrate.ibm.com/webchat/overview#embedding-web-chat
declare global {
  interface Window {
    wxOConfiguration?: Record<string, unknown>
    wxoLoader?: { init: () => void }
  }
}

const WXO_CONFIG = {
  orchestrationID: '2d036da4e6924f42b26c13056cf322b4_ab665a16-e8bb-4d61-94c7-9f7cacfb86a6',
  hostURL: 'https://us-south.watson-orchestrate.cloud.ibm.com',
  // Must NOT be the React app's own mount point ("root") — the widget takes
  // over this element, which would wipe out the React tree if they collided.
  // See the matching <div id="wxo-chat-root"> in index.html.
  rootElementID: 'wxo-chat-root',
  deploymentPlatform: 'ibmcloud',
  crn: 'crn:v1:bluemix:public:watsonx-orchestrate:us-south:a/2d036da4e6924f42b26c13056cf322b4:ab665a16-e8bb-4d61-94c7-9f7cacfb86a6::',
  chatOptions: {
    agentId: '621f0424-cc79-4275-96f1-ea2c3e4a2333',
    agentEnvironmentId: '4540cd33-d827-416f-92cc-051592ac5b24',
  },
}

// Module-level (not component-level) guard: React 18 StrictMode runs effects
// twice in dev, and this component is mounted once for the app's lifetime —
// either way, the loader script must only ever be injected a single time.
let wxoScriptInjected = false

/**
 * Mounts once at the app root so the chat widget persists across client-side
 * route changes. Only rendered once the user is logged in (see App.tsx —
 * this lives inside AuthenticatedApp, never in the pre-login tree), and
 * fetches a signed chat identity token from our own backend before loading
 * the widget, so Orchestrate can identify the user (see
 * POST /api/auth/chat-token, app/auth/jwt_utils.py::encode_chat_token).
 */
export default function WxoChat() {
  const { token } = useAuth()

  useEffect(() => {
    if (wxoScriptInjected || !token) return
      wxoScriptInjected = true

      window.wxOConfiguration =  WXO_CONFIG
      window.wxOConfiguration.token = token

      const script = document.createElement('script')
      script.src = `${WXO_CONFIG.hostURL}/wxochat/wxoLoader.js?embed=true`
      script.addEventListener('load', () => {
        window.wxoLoader?.init()
      })
      document.head.appendChild(script)
    }, [token])

  return null
}

/*

import { useEffect } from 'react'
import { useAuth } from '../auth/AuthContext'

// IBM watsonx Orchestrate embedded web chat.
// Reference: https://developer.watson-orchestrate.ibm.com/webchat/overview#embedding-web-chat
declare global {
  interface Window {
    wxOConfiguration?: Record<string, unknown>
    wxoLoader?: { init: () => void }
  }
}

const WXO_CONFIG = {
  orchestrationID: '2d036da4e6924f42b26c13056cf322b4_ab665a16-e8bb-4d61-94c7-9f7cacfb86a6',
  hostURL: 'https://us-south.watson-orchestrate.cloud.ibm.com',
  // Must NOT be the React app's own mount point ("root") — the widget takes
  // over this element, which would wipe out the React tree if they collided.
  // See the matching <div id="wxo-chat-root"> in index.html.
  rootElementID: 'wxo-chat-root',
  deploymentPlatform: 'ibmcloud',
  crn: 'crn:v1:bluemix:public:watsonx-orchestrate:us-south:a/2d036da4e6924f42b26c13056cf322b4:ab665a16-e8bb-4d61-94c7-9f7cacfb86a6::',
  chatOptions: {
    agentId: '621f0424-cc79-4275-96f1-ea2c3e4a2333',
    agentEnvironmentId: '4540cd33-d827-416f-92cc-051592ac5b24',
  },
}

// Module-level (not component-level) guard: React 18 StrictMode runs effects
// twice in dev, and this component is mounted once for the app's lifetime —
// either way, the loader script must only ever be injected a single time.
let wxoScriptInjected = false

// ** Mounts once at the app root so the chat widget persists across client-side route changes. 
export default function WxoChat() {
  const { token } = useAuth()

  useEffect(() => {
    if (wxoScriptInjected) return
    wxoScriptInjected = true

    window.wxOConfiguration = WXO_CONFIG
    window.wxOConfiguration.token = token

    const script = document.createElement('script')
    script.src = `${WXO_CONFIG.hostURL}/wxochat/wxoLoader.js?embed=true`
    script.addEventListener('load', () => {
      window.wxoLoader?.init()
    })
    document.head.appendChild(script)
  }, [token])

  return null
}

*/
