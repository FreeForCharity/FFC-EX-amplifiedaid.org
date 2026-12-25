import Link from 'next/link'
import type { Metadata } from 'next'
import { siteConfig } from '@/lib/site.config'
import { pageMetadata } from '@/lib/pageMetadata'
import ContactDetails from '@/components/policy/ContactDetails'

const EFFECTIVE_DATE = 'December 25, 2026'

export const metadata: Metadata = pageMetadata({
  title: 'Donation Policy',
  description: `Donation Policy for ${siteConfig.name}`,
  path: '/donation-policy',
})

const h2 = 'font-[var(--font-faustina)] text-[32px] leading-[40px] mt-8 mb-4'

/** This website takes no donations, so the policy says that and promises nothing else. */
export default function DonationPolicy() {
  const name = siteConfig.name
  // A legal claim, made only when siteConfig.taxStatusLabel says the
  // organization holds IRS 501(c)(3) recognition.
  const taxExempt = siteConfig.taxStatusLabel.trim() !== ''
  // An EIN still awaiting the charity (listed in siteConfig.pending) is empty:
  // leave the parenthetical out rather than render "(EIN: )".
  const ein = siteConfig.ein.trim()
  const einClause = ein ? ` (EIN: ${ein})` : ''

  return (
    <main id="main-content" className="ffc-container py-16">
      <div className="max-w-4xl mx-auto">
        <h1 className="font-[var(--font-faustina)] text-[48px] leading-[60px] mb-8">
          {name} Donation Policy
        </h1>

        <div className="prose max-w-none font-[var(--font-lato)] text-[18px] leading-[28px]">
          <p>
            <strong>Effective Date:</strong> {EFFECTIVE_DATE}
          </p>
          <p>{siteConfig.mission}</p>

          <h2 className={h2}>Donations on This Website</h2>
          <p>
            This website does not take donations or any other payments, and it never asks for card
            or bank details. It links to other organizations that fight hunger. A gift you make on
            their websites goes to them, under their own policies.
          </p>

          <h2 className={h2}>Tax Deductibility</h2>
          {taxExempt ? (
            <p>
              {name} is a qualified 501(c)(3) nonprofit organization
              {`${einClause}.`} Donations are tax-deductible to the full extent allowed by law.
              Please consult your own tax advisor about how the law applies to your gift.
            </p>
          ) : (
            <p>
              {name}
              {einClause} has not yet received IRS recognition as a 501(c)(3) organization, so
              donations may not be tax-deductible. Please consult a tax advisor before claiming a
              deduction.
            </p>
          )}

          <h2 className={h2}>Privacy</h2>
          <p>
            Our <Link href="/privacy-policy">Privacy Policy</Link> explains how this website handles
            personal information.
          </p>

          <h2 className={h2}>Changes to This Policy</h2>
          <p>If {name} starts to take donations on this website, we will update this page first.</p>

          <h2 className={h2}>Contact Us</h2>
          <p>For questions about this policy, please contact us:</p>
        </div>
        <ContactDetails />
      </div>
    </main>
  )
}
