import CenteredPage from '../components/CenteredPage'
import PageIntro from '../components/PageIntro'
import { homeContent } from '../data/homeContent'

export default function HomePage() {
  return (
    <CenteredPage>
      <PageIntro title={homeContent.title} description={homeContent.description} />
    </CenteredPage>
  )
}
