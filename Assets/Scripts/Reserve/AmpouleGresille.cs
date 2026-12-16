using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class AmpouleGresille : MonoBehaviour
{
    [SerializeField] private Light lumiere;
    private float intensityLight=0.0f;
    [SerializeField] private Renderer Verre;
    private Material matVerre;
    [ColorUsage(true, true)]
    [SerializeField] private Color Couleur =new Color(1f, 0.784f, 0.451f, 1f); // #FFC873
    [SerializeField] private float TpsCalmeMin = 3.0f;
    [SerializeField] private float TpsCalmeMax = 25.0f;
    [SerializeField] private float TpsCoupureMin = 0.03f;
    [SerializeField] private float TpsCoupureMax = 0.15f;
    [SerializeField] private int NbrclignotementsMax = 5;
    [SerializeField] private int NbrclignotementsMin = 2;

    private Coroutine routine;

    // Start is called before the first frame update


    public void Allumer(bool on)
    {
        if (on)
        {
            lumiere.intensity=intensityLight;
            matVerre.SetColor("_EmissionColor", Couleur);
        }
        else
        {
            lumiere.intensity=0;
            matVerre.SetColor("_EmissionColor", Color.black);
        }
    }
    public IEnumerator Gresiller()
    {
        while (true)
        {
            Allumer(true);
            yield return new WaitForSeconds(Random.Range(TpsCalmeMin,TpsCalmeMax));

            int n = Random.Range(NbrclignotementsMin,NbrclignotementsMax+1);
            for (int i = 0; i < n; i++)
            {
                Allumer(false);
                yield return new WaitForSeconds(Random.Range(TpsCoupureMin,TpsCoupureMax));
                Allumer(true);
                yield return new WaitForSeconds(Random.Range(TpsCoupureMin,TpsCoupureMax));
            }
        }
        
    }

    public IEnumerator CriseForte()
    {
        Allumer(true);

        int n = Random.Range(NbrclignotementsMin*3,(NbrclignotementsMax+1)*3);
        for (int i = 0; i < n; i++)
        {
            Allumer(false);
            yield return new WaitForSeconds(Random.Range(TpsCoupureMin,TpsCoupureMax));
            Allumer(true);
            yield return new WaitForSeconds(Random.Range(TpsCoupureMin,TpsCoupureMax));
        }
        routine = StartCoroutine(Gresiller());
    }
    public void Crise()
    {
        if (routine != null)
        {
            StopCoroutine(routine);
        }
        routine = StartCoroutine(CriseForte());
    }

    void Start()
    {
        intensityLight=lumiere.intensity;
        matVerre = Verre.material;
        routine = StartCoroutine(Gresiller());
    }

}
