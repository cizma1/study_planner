// Turns a failed request into messages for a form: { email, password, form, failedRules }.
export function getFormErrors(error) {
  if (!error.status) return { form: 'The server cannot be reached. Try again.' }
  if (error.status === 401) return { form: 'Wrong email or password.' }
  if (error.status === 409) return { email: 'This email is already registered.' }
  if (error.status !== 422) return { form: 'Something went wrong. Try again.' }

  const errors = {}
  for (const { type, loc, ctx } of error.data?.detail ?? []) {
    if (loc[1] === 'email') {
      errors.email = 'Enter a valid email address.'
    } else if (type === 'password_rules') {
      errors.password = 'This password does not meet the rules marked below.'
      errors.failedRules = ctx.failed.map((rule) => rule.code)
    } else if (loc[1] === 'password') {
      errors.password = 'Enter a password.'
    }
  }
  if (Object.keys(errors).length === 0) errors.form = 'Something went wrong. Try again.'
  return errors
}
