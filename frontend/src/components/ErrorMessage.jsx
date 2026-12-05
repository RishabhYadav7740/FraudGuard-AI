import React from 'react'
import {CircleAlert} from 'lucide-react'
export default function ErrorMessage({message}) {return message && <div role="alert" className="feedback error"><CircleAlert size={18}/>{message}</div>}
