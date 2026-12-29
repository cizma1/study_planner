// Only describes the rules. The backend checks them and returns the codes that failed.
const RULES = [
  { code: 'length', text: '8 to 128 characters' },
  { code: 'uppercase', text: 'At least one uppercase letter' },
  { code: 'lowercase', text: 'At least one lowercase letter' },
  { code: 'number', text: 'At least one number' },
  { code: 'special', text: 'At least one special character, such as ! or -' },
]

export default function PasswordRules({ id, failedCodes }) {
  return (
    <ul id={id} className="rules">
      {RULES.map(({ code, text }) => {
        const failed = failedCodes.includes(code)
        return (
          <li key={code} className={failed ? 'error' : 'muted'}>
            {text}
            {failed && <strong> (not met)</strong>}
          </li>
        )
      })}
    </ul>
  )
}
