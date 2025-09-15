'use client'

import { useUser, useAuth } from '@clerk/nextjs'

export default function ClerkTestPage() {
  const { isLoaded, isSignedIn, user } = useUser()
  const { getToken } = useAuth()

  if (!isLoaded) {
    return <div>Loading Clerk...</div>
  }

  if (!isSignedIn) {
    return <div>Not signed in to Clerk</div>
  }

  return (
    <div className="p-4">
      <h1>Clerk Test Page</h1>
      <div>User ID: {user?.id}</div>
      <div>Email: {user?.emailAddresses?.[0]?.emailAddress}</div>
      <div>First Name: {user?.firstName}</div>
      <div>Last Name: {user?.lastName}</div>
      <button 
        onClick={async () => {
          const token = await getToken()
          console.log('Token:', token)
          alert('Check console for token')
        }}
      >
        Get Token
      </button>
    </div>
  )
}